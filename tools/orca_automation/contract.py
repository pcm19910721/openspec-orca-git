"""Machine-readable contract embedded in one Markdown Task Spec."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Dict, Iterable, List, Sequence, Tuple


START = "<!-- orca-contract:start -->"
END = "<!-- orca-contract:end -->"
TASK_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FIELDS = {
    "schemaVersion", "kind", "taskId", "objective", "changeId",
    "workspaceId", "agent", "contractRefs", "dependsOn", "allowedFiles",
    "forbiddenFiles", "checklist", "validation",
}


class ContractError(ValueError):
    def __init__(self, diagnostics: Iterable[str]):
        self.diagnostics = tuple(diagnostics)
        super().__init__("; ".join(self.diagnostics))


@dataclass(frozen=True)
class TaskContract:
    source: Path
    schema_version: int
    kind: str
    task_id: str
    objective: str
    change_id: str
    workspace_id: str
    agent: str
    contract_refs: Tuple[str, ...]
    depends_on: Tuple[str, ...]
    allowed_files: Tuple[str, ...]
    forbidden_files: Tuple[str, ...]
    checklist: Tuple[str, ...]
    validation: Tuple[Tuple[str, ...], ...]


def _strings(value: Any, field: str, errors: List[str]) -> Tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(x, str) and x for x in value):
        errors.append("%s must be a non-empty-string array" % field)
        return ()
    if len(set(value)) != len(value):
        errors.append("%s contains duplicates" % field)
    return tuple(value)


def _exact_path(value: str, field: str, errors: List[str]) -> None:
    path = PurePosixPath(value)
    if (
        not value or "\\" in value or value.endswith("/") or path.is_absolute()
        or ".." in path.parts or value in (".", "") or any(c in value for c in "*?[]")
    ):
        errors.append("%s must contain exact repository-relative files: %s" % (field, value))


def _decode(markdown: str, source: Path) -> Dict[str, Any]:
    if markdown.count(START) != 1 or markdown.count(END) != 1:
        raise ContractError(["%s must contain one machine contract block" % source])
    block = markdown.split(START, 1)[1].split(END, 1)[0].strip()
    if not block.startswith("```json") or not block.endswith("```"):
        raise ContractError(["%s contract block must be a json fence" % source])
    try:
        value = json.loads(block[len("```json"):-3].strip())
    except json.JSONDecodeError as exc:
        raise ContractError(["%s invalid contract JSON: %s" % (source, exc)])
    if not isinstance(value, dict):
        raise ContractError(["%s contract must be an object" % source])
    return value


def _build(raw: Dict[str, Any], source: Path) -> TaskContract:
    errors: List[str] = []
    missing = sorted(FIELDS - set(raw))
    extra = sorted(set(raw) - FIELDS)
    if missing:
        errors.append("missing fields: %s" % ", ".join(missing))
    if extra:
        errors.append("unknown fields: %s" % ", ".join(extra))
    if errors:
        raise ContractError(errors)

    refs = _strings(raw["contractRefs"], "contractRefs", errors)
    deps = _strings(raw["dependsOn"], "dependsOn", errors)
    allowed = _strings(raw["allowedFiles"], "allowedFiles", errors)
    forbidden = _strings(raw["forbiddenFiles"], "forbiddenFiles", errors)
    checklist = _strings(raw["checklist"], "checklist", errors)
    for value in refs + allowed:
        _exact_path(value, "path", errors)
    if raw["schemaVersion"] != 1:
        errors.append("schemaVersion must equal 1")
    if raw["kind"] not in ("contract-change", "implementation"):
        errors.append("kind must be contract-change or implementation")
    for field in ("taskId", "changeId"):
        if not isinstance(raw[field], str) or not TASK_ID.fullmatch(raw[field]):
            errors.append("%s must be kebab-case" % field)
    for field in ("objective", "workspaceId"):
        if not isinstance(raw[field], str) or not raw[field].strip():
            errors.append("%s must be a non-empty string" % field)
    if raw["agent"] not in ("codex", "claude"):
        errors.append("agent must be codex or claude")
    if not refs or any(not item.startswith("types/") for item in refs):
        errors.append("contractRefs must reference types/ files")
    if not 1 <= len(allowed) <= 3:
        errors.append("allowedFiles must contain 1 to 3 files")
    if not forbidden:
        errors.append("forbiddenFiles must not be empty")
    if not 3 <= len(checklist) <= 5:
        errors.append("checklist must contain 3 to 5 items")
    if raw["kind"] == "implementation" and (
        any(p.startswith("types/") for p in allowed) or set(refs) & set(allowed)
    ):
        errors.append("implementation tasks cannot write contract files")

    commands = raw["validation"]
    valid_commands = isinstance(commands, list) and bool(commands)
    if valid_commands:
        valid_commands = all(
            isinstance(cmd, list) and bool(cmd)
            and all(isinstance(arg, str) and arg for arg in cmd)
            for cmd in commands
        )
    if not valid_commands:
        errors.append("validation must contain non-empty argv arrays")
        command_tuple: Tuple[Tuple[str, ...], ...] = ()
    else:
        command_tuple = tuple(tuple(cmd) for cmd in commands)
    if errors:
        raise ContractError(errors)
    return TaskContract(
        source, raw["schemaVersion"], raw["kind"], raw["taskId"],
        raw["objective"].strip(), raw["changeId"], raw["workspaceId"], raw["agent"],
        refs, deps, allowed, forbidden, checklist, command_tuple,
    )


def load_task_spec(path: str) -> TaskContract:
    source = Path(path)
    return _build(_decode(source.read_text(encoding="utf-8"), source), source)


def load_task_specs(paths: Sequence[str]) -> Tuple[TaskContract, ...]:
    tasks = tuple(load_task_spec(path) for path in paths)
    by_id = {task.task_id: task for task in tasks}
    errors: List[str] = []
    if len(by_id) != len(tasks):
        errors.append("taskId values must be unique")
    for task in tasks:
        missing = sorted(set(task.depends_on) - set(by_id))
        if missing:
            errors.append("%s has missing dependencies: %s" % (task.task_id, ", ".join(missing)))
    visiting: set = set()
    visited: set = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            errors.append("dependency cycle contains %s" % task_id)
            return
        if task_id in visited or task_id not in by_id:
            return
        visiting.add(task_id)
        for dep in by_id[task_id].depends_on:
            visit(dep)
        visiting.remove(task_id)
        visited.add(task_id)

    for task in tasks:
        visit(task.task_id)
    if errors:
        raise ContractError(errors)
    return tasks


def topological(tasks: Sequence[TaskContract]) -> Tuple[TaskContract, ...]:
    by_id = {task.task_id: task for task in tasks}
    result: List[TaskContract] = []
    seen: set = set()

    def add(task: TaskContract) -> None:
        if task.task_id in seen:
            return
        for dep in task.depends_on:
            add(by_id[dep])
        seen.add(task.task_id)
        result.append(task)

    for current in tasks:
        add(current)
    return tuple(result)
