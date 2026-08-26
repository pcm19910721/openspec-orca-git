"""`control/projects.json` 的只读快照适配器。"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from ..path_policy import PathPolicyError, normalize_relative_path


@dataclass(frozen=True)
class ManifestValidationEntry:
    name: str
    command: tuple[str, ...]
    cwd: str


@dataclass(frozen=True)
class ManifestWorkspace:
    workspace_id: str
    kind: str
    path: str
    roles: tuple[str, ...]
    docs_entry: str
    validation: tuple[ManifestValidationEntry, ...]


@dataclass(frozen=True)
class ManifestSnapshot:
    schema_version: int
    source_ref: str
    workspaces: tuple[ManifestWorkspace, ...]

    @property
    def workspace_ids(self) -> frozenset[str]:
        return frozenset(item.workspace_id for item in self.workspaces)


class ManifestError(ValueError):
    def __init__(self, errors: tuple[str, ...]):
        self.errors = errors
        super().__init__("; ".join(errors))


def _object(value: Any, field: str, allowed: set[str], required: set[str], errors: list[str]):
    if not isinstance(value, dict):
        errors.append(f"{field}: 必须是对象")
        return {}
    for key in sorted(required - value.keys()):
        errors.append(f"{field}.{key}: 缺少必填字段")
    for key in sorted(value.keys() - allowed):
        errors.append(f"{field}.{key}: 未知字段")
    return value


def _string(value: Any, field: str, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{field}: 必须是非空字符串")
        return ""
    return value


def _relative(value: Any, field: str, errors: list[str]) -> str:
    text = _string(value, field, errors)
    if not text:
        return ""
    try:
        return normalize_relative_path(text)
    except PathPolicyError as exc:
        errors.append(f"{field}: {exc}")
        return ""


def load_manifest(path: str | Path) -> ManifestSnapshot:
    """读取并固化 manifest；本函数从不执行其中的任何命令。"""
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestError((f"$: 无法读取合法 JSON: {exc}",)) from exc

    errors: list[str] = []
    root = _object(
        data,
        "$",
        {"schemaVersion", "portfolio", "workspaces"},
        {"schemaVersion", "portfolio", "workspaces"},
        errors,
    )
    schema_version = root.get("schemaVersion")
    if type(schema_version) is not int or schema_version != 1:
        errors.append("$.schemaVersion: 必须为整数 1")
        schema_version = 0
    portfolio = _object(
        root.get("portfolio"),
        "$.portfolio",
        {"id", "name", "docsEntry"},
        {"id", "name", "docsEntry"},
        errors,
    )
    _string(portfolio.get("id"), "$.portfolio.id", errors)
    _string(portfolio.get("name"), "$.portfolio.name", errors)
    _relative(portfolio.get("docsEntry"), "$.portfolio.docsEntry", errors)

    workspace_values = root.get("workspaces")
    if not isinstance(workspace_values, list) or not workspace_values:
        errors.append("$.workspaces: 必须是非空对象数组")
        workspace_values = []
    workspaces: list[ManifestWorkspace] = []
    seen_ids: set[str] = set()
    allowed_roles = {"owner", "coordinator", "worker", "reviewer", "observer"}
    for index, value in enumerate(workspace_values):
        field = f"$.workspaces[{index}]"
        item = _object(
            value,
            field,
            {"id", "kind", "path", "roles", "docsEntry", "validation"},
            {"id", "kind", "path", "roles", "docsEntry", "validation"},
            errors,
        )
        workspace_id = _string(item.get("id"), f"{field}.id", errors)
        if workspace_id in seen_ids:
            errors.append(f"{field}.id: workspace ID 重复")
        seen_ids.add(workspace_id)
        kind = _string(item.get("kind"), f"{field}.kind", errors)
        if kind not in {"repository", "folder"}:
            errors.append(f"{field}.kind: 允许值为 repository 或 folder")
        workspace_path = _relative(item.get("path"), f"{field}.path", errors)
        docs_entry = _relative(item.get("docsEntry"), f"{field}.docsEntry", errors)
        role_values = item.get("roles")
        if not isinstance(role_values, list) or not role_values:
            errors.append(f"{field}.roles: 必须是非空字符串数组")
            role_values = []
        roles: list[str] = []
        for role_index, role in enumerate(role_values):
            role_text = _string(role, f"{field}.roles[{role_index}]", errors)
            if role_text not in allowed_roles:
                errors.append(f"{field}.roles[{role_index}]: 非法角色")
            roles.append(role_text)

        validation_values = item.get("validation")
        if not isinstance(validation_values, list):
            errors.append(f"{field}.validation: 必须是对象数组")
            validation_values = []
        validation: list[ManifestValidationEntry] = []
        for validation_index, raw_validation in enumerate(validation_values):
            validation_field = f"{field}.validation[{validation_index}]"
            entry = _object(
                raw_validation,
                validation_field,
                {"name", "command", "cwd"},
                {"name", "command", "cwd"},
                errors,
            )
            name = _string(entry.get("name"), f"{validation_field}.name", errors)
            command_values = entry.get("command")
            if not isinstance(command_values, list) or not command_values:
                errors.append(f"{validation_field}.command: 必须是非空参数数组")
                command_values = []
            command = tuple(
                _string(part, f"{validation_field}.command[{part_index}]", errors)
                for part_index, part in enumerate(command_values)
            )
            cwd = _relative(entry.get("cwd"), f"{validation_field}.cwd", errors)
            validation.append(ManifestValidationEntry(name, command, cwd))
        workspaces.append(
            ManifestWorkspace(
                workspace_id, kind, workspace_path, tuple(roles), docs_entry, tuple(validation)
            )
        )
    if errors:
        raise ManifestError(tuple(errors))
    return ManifestSnapshot(schema_version, source.resolve().as_posix(), tuple(workspaces))
