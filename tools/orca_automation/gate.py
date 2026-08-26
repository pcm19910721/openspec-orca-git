"""Coordinator-owned diff and validation gate for a worker worktree."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from .client import CommandError, ProcessClient
from .contract import TaskContract


@dataclass(frozen=True)
class GateReport:
    changed_files: Tuple[str, ...]
    diff_lines: int
    validations: Tuple[Dict[str, Any], ...]
    errors: Tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "changedFiles": list(self.changed_files),
            "diffLines": self.diff_lines,
            "validations": list(self.validations),
            "errors": list(self.errors),
        }


def _status_paths(output: str) -> Tuple[Tuple[str, str], ...]:
    rows = []
    values = output.split("\0") if "\0" in output else output.splitlines()
    skip_old_name = False
    for value in values:
        if not value:
            continue
        if skip_old_name:
            skip_old_name = False
            continue
        if len(value) < 4:
            rows.append(("!!", value))
            continue
        code, path = value[:2], value[3:].replace("\\", "/")
        rows.append((code, path))
        if "R" in code or "C" in code:
            skip_old_name = "\0" in output
    return tuple(rows)


def _committed_rows(client: ProcessClient, task: TaskContract, worktree: Path) -> Tuple[Tuple[str, str], ...]:
    expected = "task(%s): %s" % (task.task_id, " ".join(task.objective.split()))
    subject = (client.git(["log", "-1", "--format=%s"], cwd=str(worktree)).stdout or "").strip()
    if subject != expected:
        return ()
    names = tuple(
        path.replace("\\", "/") for path in (
            client.git(["diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"], cwd=str(worktree)).stdout or ""
        ).splitlines() if path
    )
    status = client.git(["diff-tree", "--no-commit-id", "--name-status", "-r", "HEAD"], cwd=str(worktree))
    codes = [line.split("\t", 1)[0] for line in (status.stdout or "").splitlines() if line]
    code = "R" if any(value.startswith(("R", "C")) for value in codes) else "M"
    return tuple((code, path) for path in names)


def _diff_lines(
    client: ProcessClient, worktree: Path, untracked: Sequence[str], committed: bool = False,
) -> Tuple[int, List[str]]:
    errors: List[str] = []
    argv = ["diff-tree", "--no-commit-id", "--numstat", "-r", "HEAD", "--"] if committed else ["diff", "HEAD", "--numstat", "--"]
    result = client.git(argv, cwd=str(worktree))
    total = 0
    for row in (result.stdout or "").splitlines():
        parts = row.split("\t", 2)
        if len(parts) != 3:
            errors.append("cannot parse git numstat row: %s" % row)
            continue
        if parts[0] == "-" or parts[1] == "-":
            errors.append("binary changes cannot satisfy the 300-line gate: %s" % parts[2])
            continue
        try:
            total += int(parts[0]) + int(parts[1])
        except ValueError:
            errors.append("invalid git numstat row: %s" % row)
    for relative in untracked:
        path = (worktree / relative).resolve()
        try:
            path.relative_to(worktree)
            total += len(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append("cannot count untracked file %s: %s" % (relative, exc))
    return total, errors


def inspect_worktree(client: ProcessClient, task: TaskContract, worktree: str) -> GateReport:
    root = Path(worktree).resolve()
    errors: List[str] = []
    status = client.git(["status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=str(root))
    rows = _status_paths(status.stdout or "")
    committed = False
    if not rows:
        try:
            rows = _committed_rows(client, task, root)
            committed = bool(rows)
        except CommandError as exc:
            errors.append("cannot inspect worker HEAD: %s" % exc)
    changed = tuple(sorted({path for _, path in rows}))
    if not changed:
        errors.append("worker produced no file changes")
    unauthorized = sorted(set(changed) - set(task.allowed_files))
    if unauthorized:
        errors.append("files outside Scope Lock: %s" % ", ".join(unauthorized))
    if len(changed) > 3:
        errors.append("changed file count exceeds 3")
    if any("R" in code or "C" in code for code, _ in rows):
        errors.append("rename and copy operations are not authorized")
    untracked = [path for code, path in rows if code == "??"]
    try:
        lines, line_errors = _diff_lines(client, root, untracked, committed=committed)
        errors.extend(line_errors)
    except CommandError as exc:
        lines = 0
        errors.append("git diff failed: %s" % exc)
    if lines > 300:
        errors.append("diff line count exceeds 300: %s" % lines)

    validations: List[Dict[str, Any]] = []
    if not errors:
        for argv in task.validation:
            try:
                result = client.run(argv, cwd=str(root))
                validations.append({
                    "argv": list(argv), "exitCode": 0,
                    "stdout": (result.stdout or "")[-4000:], "stderr": (result.stderr or "")[-4000:],
                })
            except CommandError as exc:
                validations.append(exc.as_dict())
                errors.append("validation failed: %s" % " ".join(argv))
                break
    return GateReport(changed, lines, tuple(validations), tuple(errors))
