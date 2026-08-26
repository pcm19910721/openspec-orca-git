"""Task 状态转换与对应审计事件的原子决策动作。"""

from .domain import AUDIT_EVENT_SCHEMA_VERSION, AuditEvent, TaskState
from .lifecycle_types import TransitionRequest, TransitionResult
from .recovery_policy import evaluate_recovery


_ACTORS: dict[tuple[TaskState, TaskState], frozenset[str]] = {
    (TaskState.DRAFT, TaskState.READY): frozenset({"coordinator"}),
    (TaskState.DRAFT, TaskState.ABORTED): frozenset({"coordinator"}),
    (TaskState.READY, TaskState.DISPATCHED): frozenset({"coordinator"}),
    (TaskState.READY, TaskState.ABORTED): frozenset({"coordinator"}),
    (TaskState.DISPATCHED, TaskState.RUNNING): frozenset({"worker"}),
    (TaskState.DISPATCHED, TaskState.PAUSED): frozenset({"system", "coordinator"}),
    (TaskState.DISPATCHED, TaskState.ESCALATED): frozenset({"system", "coordinator"}),
    (TaskState.DISPATCHED, TaskState.ABORTED): frozenset({"coordinator"}),
    (TaskState.RUNNING, TaskState.VERIFYING): frozenset({"worker"}),
    (TaskState.RUNNING, TaskState.PAUSED): frozenset({"system", "coordinator"}),
    (TaskState.RUNNING, TaskState.ESCALATED): frozenset({"system", "coordinator"}),
    (TaskState.RUNNING, TaskState.ABORTED): frozenset({"coordinator"}),
    (TaskState.VERIFYING, TaskState.RUNNING): frozenset({"coordinator"}),
    (TaskState.VERIFYING, TaskState.DONE): frozenset({"coordinator"}),
    (TaskState.VERIFYING, TaskState.PAUSED): frozenset({"system", "coordinator"}),
    (TaskState.VERIFYING, TaskState.ESCALATED): frozenset({"system", "coordinator"}),
    (TaskState.VERIFYING, TaskState.ABORTED): frozenset({"coordinator"}),
    (TaskState.PAUSED, TaskState.READY): frozenset({"coordinator"}),
    (TaskState.PAUSED, TaskState.ABORTED): frozenset({"coordinator"}),
    (TaskState.ESCALATED, TaskState.READY): frozenset({"coordinator"}),
    (TaskState.ESCALATED, TaskState.ABORTED): frozenset({"coordinator"}),
}


def _event(
    request: TransitionRequest,
    to_state: TaskState,
    reason: str,
    evidence_refs: tuple[str, ...],
    *,
    contract_revision: int | None = None,
) -> AuditEvent:
    return AuditEvent(
        schema_version=AUDIT_EVENT_SCHEMA_VERSION,
        event_id=request.event_id,
        occurred_at=request.occurred_at,
        actor=request.actor,
        run_id=request.run_id,
        task_id=request.task_id,
        contract_revision=request.contract_revision if contract_revision is None else contract_revision,
        from_state=request.current_state,
        to_state=to_state,
        reason=reason,
        evidence_refs=evidence_refs,
    )


def transition_task(request: TransitionRequest) -> TransitionResult:
    """校验一次转换并始终返回审计事件，不保存或执行外部动作。"""
    pair = (request.current_state, request.requested_state)
    actors = _ACTORS.get(pair)
    code = "accepted"
    if actors is None:
        code = "transition_not_allowed"
    elif request.actor not in actors:
        code = "actor_not_allowed"
    elif pair == (TaskState.DRAFT, TaskState.READY) and not request.contract_valid:
        code = "contract_validation_required"
    elif pair == (TaskState.VERIFYING, TaskState.DONE) and not request.acceptance_approved:
        code = "coordinator_acceptance_required"
    elif request.current_state in {TaskState.PAUSED, TaskState.ESCALATED}:
        recovery = evaluate_recovery(request.current_state, request.contract_revision, request.recovery)
        if not recovery.allowed:
            code = recovery.code
        else:
            evidence = tuple(dict.fromkeys(request.evidence_refs + recovery.evidence_refs))
            effective_revision = request.contract_revision
            if recovery.code == "higher_revision" and request.recovery is not None and request.recovery.approved_revision is not None:
                effective_revision = request.recovery.approved_revision
            event = _event(request, request.requested_state, request.reason, evidence, contract_revision=effective_revision)
            return TransitionResult(True, request.requested_state, recovery.code, event)

    if code != "accepted":
        event = _event(request, request.current_state, f"rejected:{code}:{request.reason}", request.evidence_refs)
        return TransitionResult(False, request.current_state, code, event)
    event = _event(request, request.requested_state, request.reason, request.evidence_refs)
    return TransitionResult(True, request.requested_state, code, event)
