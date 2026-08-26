"""Deterministic project checks and integration gates; Orca owns runtime state."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

from .actions import integrate_change
from .client import CommandError, ProcessClient
from .contract import ContractError, load_task_spec, load_task_specs
from .gate import inspect_worktree
from .preflight import inspect_preconditions


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run deterministic project checks and integration gates")
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="check Task Spec, OpenSpec, workspace, and Git baseline")
    check.add_argument("tasks", nargs="+", help="Task Spec Markdown files")
    check.add_argument("--root", default=".", help="project root")

    gate = commands.add_parser("gate", help="verify one exact worker worktree")
    gate.add_argument("task", help="Task Spec Markdown file")
    gate.add_argument("--root", default=".", help="project root")
    gate.add_argument("--worktree", required=True, help="absolute worker worktree path returned by Orca")

    integrate = commands.add_parser("integrate", help="gate, archive, validate, commit, and merge locally")
    integrate.add_argument("task", help="Task Spec Markdown file")
    integrate.add_argument("--root", default=".", help="project root")
    integrate.add_argument("--worktree", required=True, help="absolute worker worktree path returned by Orca")
    integrate.add_argument("--parent", required=True, help="absolute clean parent worktree path")
    return parser


def _emit(payload: Dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _task_path(root: Path, value: str) -> str:
    path = Path(value)
    return str(path if path.is_absolute() else root / path)


def _absolute(value: str, option: str) -> str:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError("%s must be an absolute path copied from an exact Orca resource" % option)
    return str(path.resolve())


def main(argv: Optional[Sequence[str]] = None, client: Optional[ProcessClient] = None) -> int:
    args = _parser().parse_args(argv)
    root = Path(args.root).resolve()
    process = client or ProcessClient(root=str(root))
    payload: Dict[str, Any] = {"command": args.command}
    try:
        if args.command == "check":
            tasks = load_task_specs([_task_path(root, item) for item in args.tasks])
            report = inspect_preconditions(root, tasks, process)
            payload.update({"ok": report.ok, "check": report.as_dict()})
            _emit(payload)
            return 0 if report.ok else 2

        task = load_task_spec(_task_path(root, args.task))
        worker = _absolute(args.worktree, "--worktree")
        gate = inspect_worktree(process, task, worker)
        payload["gate"] = gate.as_dict()
        if not gate.ok:
            payload["ok"] = False
            _emit(payload)
            return 1
        if args.command == "gate":
            payload["ok"] = True
            _emit(payload)
            return 0

        parent = _absolute(args.parent, "--parent")
        branch = integrate_change(process, task, worker, parent)
        payload.update({"ok": True, "branch": branch, "changeId": task.change_id})
        _emit(payload)
        return 0
    except (ContractError, CommandError, OSError, ValueError) as exc:
        error = exc.as_dict() if isinstance(exc, CommandError) else {"message": str(exc)}
        payload.update({"ok": False, "error": error})
        _emit(payload)
        return 2


if __name__ == "__main__":
    sys.exit(main())
