"""Post-gate Git and OpenSpec integration actions."""

from __future__ import annotations

from .client import CommandError, ProcessClient
from .contract import TaskContract


def _parent_baseline(client: ProcessClient, parent_path: str) -> str:
    parent_status = client.git(["status", "--porcelain", "--untracked-files=all"], cwd=parent_path)
    if (parent_status.stdout or "").strip():
        raise CommandError("parent workspace changed after preflight", ["git", "status"], 3, parent_status.stdout or "")
    parent_head = (client.git(["rev-parse", "HEAD"], cwd=parent_path).stdout or "").strip()
    if not parent_head:
        raise CommandError("parent workspace has no HEAD", ["git", "rev-parse", "HEAD"], 3)
    return parent_head


def _task_message(task: TaskContract) -> str:
    return "task(%s): %s" % (task.task_id, " ".join(task.objective.split()))


def _commit_task(client: ProcessClient, task: TaskContract, worker_path: str) -> None:
    message = _task_message(task)
    status = client.git(
        ["status", "--porcelain", "--untracked-files=all", "--"] + list(task.allowed_files),
        cwd=worker_path,
    )
    if not (status.stdout or "").strip():
        subject = (client.git(["log", "-1", "--format=%s"], cwd=worker_path).stdout or "").strip()
        changed = {
            path for path in (
                client.git(["diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"], cwd=worker_path).stdout or ""
            ).splitlines() if path
        }
        if subject != message or not changed or not changed.issubset(set(task.allowed_files)):
            raise CommandError("clean worker HEAD is not the expected task commit", ["git", "log", "-1"], 3, subject)
        return
    client.git(["add", "--"] + list(task.allowed_files), cwd=worker_path)
    client.git(["commit", "-m", message], cwd=worker_path)


def _merge_worker(client: ProcessClient, task: TaskContract, worker_path: str, parent_path: str, parent_head: str) -> str:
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


def commit_and_merge(client: ProcessClient, task: TaskContract, worker_path: str, parent_path: str) -> str:
    """Commit one gated task and merge it without changing OpenSpec state."""
    parent_head = _parent_baseline(client, parent_path)
    _commit_task(client, task, worker_path)
    return _merge_worker(client, task, worker_path, parent_path, parent_head)


def integrate_change(client: ProcessClient, task: TaskContract, worker_path: str, parent_path: str) -> str:
    """Commit a gated task, archive and validate its change, then merge locally."""
    parent_head = _parent_baseline(client, parent_path)
    _commit_task(client, task, worker_path)
    client.run(["openspec", "archive", task.change_id, "--yes"], cwd=worker_path)
    client.run(
        ["openspec", "validate", "--all", "--strict", "--no-interactive"],
        cwd=worker_path,
    )
    client.git(["add", "-A", "--", "openspec"], cwd=worker_path)
    client.git(["commit", "-m", "archive change %s" % task.change_id], cwd=worker_path)
    return _merge_worker(client, task, worker_path, parent_path, parent_head)
