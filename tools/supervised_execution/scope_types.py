"""Scope Lock 动作之间共享的不可变输入与决策。"""

from dataclasses import dataclass
from enum import Enum

from .domain import Operation


class ParallelDecision(str, Enum):
    PARALLEL = "parallel"
    SERIALIZED = "serialized"
    CONFLICT = "conflict"


@dataclass(frozen=True)
class TaskWriteScope:
    task_id: str
    allowed_paths: tuple[str, ...]
    denied_paths: tuple[str, ...] = ()
    depends_on: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScopeOverlap:
    left_task_id: str
    right_task_id: str
    paths: tuple[str, ...]
    decision: ParallelDecision


@dataclass(frozen=True)
class ResolvedPath:
    """由最终路径解析端口产生的不可变输入。"""

    requested_path: str
    workspace_relative_path: str | None
    within_workspace: bool


@dataclass(frozen=True)
class ScopeLock:
    workspace_id: str
    workspace_root_ref: str
    contract_revision: int
    allowed_paths: tuple[str, ...]
    denied_paths: tuple[str, ...]
    allowed_operations: tuple[Operation, ...]
    protected_paths: tuple[str, ...] = ()
    authorized_protected_paths: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScopeDecision:
    allowed: bool
    code: str
    message: str
    paths: tuple[str, ...] = ()
    requires_escalation: bool = False


@dataclass(frozen=True)
class ScopeExpansionDecision:
    allowed: bool
    code: str
    message: str
