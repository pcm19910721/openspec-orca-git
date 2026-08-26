"""止损动作共享的不可变输入与决策。"""

from dataclasses import dataclass
from enum import Enum

from .domain import TaskState


class StopAction(str, Enum):
    CONTINUE = "continue"
    PAUSE = "pause"
    ESCALATE = "escalate"


class HardStopReason(str, Enum):
    SCOPE_LOCK_VIOLATION = "scope-lock-violation"
    UNAUTHORIZED_DESTRUCTIVE_OPERATION = "unauthorized-destructive-operation"
    PROTECTED_BASELINE_CHANGED = "protected-baseline-changed"
    MERGE_CONFLICT = "merge-conflict"


@dataclass(frozen=True)
class FailureFingerprint:
    source_id: str
    exit_status: int
    normalized_summary: str
    digest: str


@dataclass(frozen=True)
class BudgetUsage:
    elapsed_seconds: int
    attempts: int
    changed_files: int
    diff_lines: int
    dependencies_satisfied: bool = True
    repeated_failures: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class StopDecision:
    action: StopAction
    target_state: TaskState | None
    reason_code: str
    evidence: tuple[tuple[str, str], ...]
    retry_allowed: bool
    preserve_workspace: bool
    cleanup_actions: tuple[str, ...] = ()
