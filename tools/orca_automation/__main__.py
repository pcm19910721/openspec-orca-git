"""Command line entry point for the lightweight Orca automation pipeline."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

from .actions import cleanup_worktree, commit_and_merge
from .client import CommandError, ProcessClient
from .contract import ContractError, load_task_specs
from .pipeline import execute_tasks
from .preflight import inspect_preconditions


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate or execute Orca Task Specs")
    parser.add_argument("tasks", nargs="+", help="Task Spec Markdown files")
    parser.add_argument("--root", default=".", help="project root")
    parser.add_argument("--execute", action="store_true", help="create Orca Run/Tasks and workers")
    parser.add_argument("--merge", action="store_true", help="after gates pass, commit and merge each task")
    parser.add_argument("--cleanup", action="store_true", help="after successful merge, remove Orca worktrees")
    parser.add_argument("--max-attempts", type=int, default=3, choices=range(1, 4))
    parser.add_argument("--wait-timeout-ms", type=int, default=900000)
    return parser


def _emit(payload: Dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv: Optional[Sequence[str]] = None, client: Optional[ProcessClient] = None) -> int:
    args = _parser().parse_args(argv)
    if args.cleanup and not args.merge:
        _emit({"ok": False, "errors": ["--cleanup requires --merge"]})
        return 2
    root = Path(args.root).resolve()
    paths = [str(Path(item) if Path(item).is_absolute() else root / item) for item in args.tasks]
    try:
        tasks = load_task_specs(paths)
        process = client or ProcessClient(root=str(root))
        preflight = inspect_preconditions(root, tasks, process)
    except (ContractError, CommandError, OSError, ValueError) as exc:
        _emit({"ok": False, "errors": [str(exc)]})
        return 2
    payload: Dict[str, Any] = {"mode": "check", "preflight": preflight.as_dict()}
    if not preflight.ok:
        payload["ok"] = False
        _emit(payload)
        return 2
    if not (args.execute or args.merge):
        payload["ok"] = True
        _emit(payload)
        return 0
    if len(tasks) > 1 and not args.merge:
        _emit({"ok": False, "errors": ["multiple tasks require --merge so dependent work reaches the parent"]})
        return 2

    payload["mode"] = "merge" if args.merge else "execute"

    def verified(task, worker_path, _worktree_id, _gate):
        if args.merge:
            commit_and_merge(process, task, worker_path, str(preflight.workspace))

    try:
        report = execute_tasks(
            process, tasks, preflight.workspace, on_verified=verified,
            max_attempts=args.max_attempts, wait_timeout_ms=args.wait_timeout_ms,
        )
        payload["pipeline"] = report.as_dict()
        if report.ok and args.cleanup:
            for item in report.tasks:
                cleanup_worktree(process, item.worktree_id)
            payload["cleanedWorktrees"] = [item.worktree_id for item in report.tasks]
        payload["ok"] = report.ok
        _emit(payload)
        return 0 if report.ok else 1
    except (CommandError, OSError, ValueError) as exc:
        payload["ok"] = False
        payload["errors"] = [str(exc), "failed worktree retained; no reset or push was attempted"]
        _emit(payload)
        return 1


if __name__ == "__main__":
    sys.exit(main())
