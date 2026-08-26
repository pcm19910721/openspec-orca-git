"""生命周期动作共享的不可变输入与决策。"""

from dataclasses import dataclass

from .domain import AuditEvent, TaskState


@dataclass(frozen=True)
class RecoveryAuthorization:
    actor: str
    decision_ref: str = ""
    approved_revision: int | None = None


@dataclass(frozen=True)
class RecoveryDecision:
    allowed: bool
    code: str
    evidence_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class TransitionRequest:
    event_id: str
    occurred_at: str
    actor: str
    run_id: str
    task_id: str
    contract_revision: int
    current_state: TaskState
    requested_state: TaskState
    reason: str
    evidence_refs: tuple[str, ...] = ()
    contract_valid: bool = False
    acceptance_approved: bool = False
    recovery: RecoveryAuthorization | None = None


@dataclass(frozen=True)
class TransitionResult:
    accepted: bool
    state: TaskState
    code: str
    audit_event: AuditEvent
