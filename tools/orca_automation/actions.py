"""Explicit post-verification Git merge and Orca cleanup actions."""

from __future__ import annotations

from typing import Sequence

from .client import CommandError, ProcessClient
from .contract import TaskContract


def commit_and_merge(client: ProcessClient, task: TaskContract, worker_path: str, parent_path: str) -> str:
    parent_status = client.git(["status", "--porcelain", "--untracked-files=all"], cwd=parent_path)
    if (parent_status.stdout or "").strip():
        raise CommandError("parent workspace changed after preflight", ["git", "status"], 3, parent_status.stdout or "")
    parent_head = (client.git(["rev-parse", "HEAD"], cwd=parent_path).stdout or "").strip()
    if not parent_head:
        raise CommandError("parent workspace has no HEAD", ["git", "rev-parse", "HEAD"], 3)
    client.git(["add", "--"] + list(task.allowed_files), cwd=worker_path)
    message = "task(%s): %s" % (task.task_id, " ".join(task.objective.split()))
    client.git(["commit", "-m", message], cwd=worker_path)
    worker_head = (client.git(["rev-parse", "HEAD"], cwd=worker_path).stdout or "").strip()
    if not worker_head:
        raise CommandError("worker worktree has no HEAD", ["git", "rev-parse", "HEAD"], 3)
    branch_result = client.git(["branch", "--show-current"], cwd=worker_path)
    branch = (branch_result.stdout or "").strip()
    if not branch:
        raise CommandError("worker worktree has no branch", ["git", "branch", "--show-current"], 3)
    client.git(["merge-tree", "--write-tree", parent_head, worker_head], cwd=parent_path)
    current_parent = (client.git(["rev-parse", "HEAD"], cwd=parent_path).stdout or "").strip()
    current_status = client.git(["status", "--porcelain", "--untracked-files=all"], cwd=parent_path)
    if current_parent != parent_head or (current_status.stdout or "").strip():
        raise CommandError("parent workspace changed before merge", ["git", "status"], 3, current_status.stdout or "")
    client.git(["merge", "--no-ff", branch, "-m", "merge task %s" % task.task_id], cwd=parent_path)
    parents = (client.git(["rev-list", "--parents", "-n", "1", "HEAD"], cwd=parent_path).stdout or "").split()
    if len(parents) != 3 or parents[1:] != [parent_head, worker_head]:
        raise CommandError("merge commit parents do not match task", ["git", "rev-list", "HEAD"], 3, " ".join(parents))
    final_status = client.git(["status", "--porcelain", "--untracked-files=all"], cwd=parent_path)
    if (final_status.stdout or "").strip():
        raise CommandError("parent workspace is dirty after merge", ["git", "status"], 3, final_status.stdout or "")
    return branch


def cleanup_worktree(client: ProcessClient, worktree_id: str) -> None:
    selector = worktree_id if worktree_id.startswith("id:") else "id:" + worktree_id
    client.orca(["worktree", "rm", "--worktree", selector, "--force"])
