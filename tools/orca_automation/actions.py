"""Explicit post-verification Git merge and Orca cleanup actions."""

from __future__ import annotations

from typing import Sequence

from .client import CommandError, ProcessClient
from .contract import TaskContract


def commit_and_merge(client: ProcessClient, task: TaskContract, worker_path: str, parent_path: str) -> str:
    parent_status = client.git(["status", "--porcelain", "--untracked-files=all"], cwd=parent_path)
    if (parent_status.stdout or "").strip():
        raise CommandError("parent workspace changed after preflight", ["git", "status"], 3, parent_status.stdout or "")
    client.git(["add", "--"] + list(task.allowed_files), cwd=worker_path)
    message = "task(%s): %s" % (task.task_id, " ".join(task.objective.split()))
    client.git(["commit", "-m", message], cwd=worker_path)
    branch_result = client.git(["branch", "--show-current"], cwd=worker_path)
    branch = (branch_result.stdout or "").strip()
    if not branch:
        raise CommandError("worker worktree has no branch", ["git", "branch", "--show-current"], 3)
    client.git(["merge", "--no-ff", branch, "-m", "merge task %s" % task.task_id], cwd=parent_path)
    return branch


def cleanup_worktree(client: ProcessClient, worktree_id: str) -> None:
    selector = worktree_id if worktree_id.startswith("id:") else "id:" + worktree_id
    client.orca(["worktree", "rm", "--worktree", selector, "--force"])
