"""Read-only preconditions for the Orca automation pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Dict, Sequence, Tuple

from .client import CommandError, ProcessClient
from .contract import TaskContract


@dataclass(frozen=True)
class PreflightReport:
    workspace: Path
    errors: Tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> Dict[str, Any]:
        return {"ok": self.ok, "workspace": str(self.workspace), "errors": list(self.errors)}


def _workspace(root: Path, workspace_id: str) -> Tuple[Path, Tuple[str, ...]]:
    manifest = root / "control/projects.json"
    try:
        raw = json.loads(manifest.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        return root, ("cannot read control/projects.json: %s" % exc,)
    matches = [item for item in raw.get("workspaces", []) if item.get("id") == workspace_id]
    if len(matches) != 1:
        return root, ("workspaceId must match exactly one control workspace: %s" % workspace_id,)
    value = matches[0].get("path")
    if not isinstance(value, str):
        return root, ("workspace path must be a string",)
    logical = PurePosixPath(value.replace("\\", "/"))
    if logical.is_absolute() or ".." in logical.parts:
        return root, ("workspace path must stay below the project root",)
    resolved = (root / Path(*logical.parts)).resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        return root, ("workspace resolves outside the project root",)
    if matches[0].get("kind") != "repository":
        return resolved, ("Orca automation requires a repository workspace",)
    return resolved, ()


def inspect_preconditions(
    root: Path,
    tasks: Sequence[TaskContract],
    client: ProcessClient,
) -> PreflightReport:
    root = root.resolve()
    errors = []
    workspace_ids = {task.workspace_id for task in tasks}
    if len(workspace_ids) != 1:
        return PreflightReport(root, ("all tasks must use one workspaceId",))
    workspace, workspace_errors = _workspace(root, next(iter(workspace_ids)))
    errors.extend(workspace_errors)

    for task in tasks:
        if not task.source.exists():
            errors.append("Task Spec does not exist: %s" % task.source)
        if not (root / "openspec/changes" / task.change_id).is_dir():
            errors.append("OpenSpec change does not exist: %s" % task.change_id)
        for reference in task.contract_refs:
            if not (root / reference).is_file():
                errors.append("contract does not exist: %s" % reference)

    try:
        status = client.orca(["status"])
        runtime = status.get("runtime", {})
        if runtime.get("state") != "ready" or runtime.get("reachable") is not True:
            errors.append("Orca runtime is not ready and reachable")
    except CommandError as exc:
        errors.append("Orca status failed: %s" % exc)

    has_head = False
    if not workspace_errors:
        try:
            client.git(["rev-parse", "--verify", "HEAD"], cwd=str(workspace))
            has_head = True
        except CommandError:
            errors.append("Git baseline commit is missing; create and review the first commit before execution")
    if has_head:
        try:
            result = client.git(["status", "--porcelain", "--untracked-files=all"], cwd=str(workspace))
            if (result.stdout or "").strip():
                errors.append("parent workspace must be clean before execution")
        except CommandError as exc:
            errors.append("Git status failed: %s" % exc)
    return PreflightReport(workspace, tuple(errors))
