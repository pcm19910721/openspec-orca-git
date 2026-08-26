"""暂停或升级状态恢复依据的判断动作。"""

from .domain import TaskState
from .lifecycle_types import RecoveryAuthorization, RecoveryDecision


def evaluate_recovery(
    state: TaskState,
    current_revision: int,
    authorization: RecoveryAuthorization | None,
) -> RecoveryDecision:
    if state not in {TaskState.PAUSED, TaskState.ESCALATED}:
        return RecoveryDecision(False, "state_not_recoverable")
    if authorization is None or authorization.actor != "coordinator":
        return RecoveryDecision(False, "coordinator_recovery_required")
    if authorization.decision_ref.strip():
        return RecoveryDecision(True, "coordinator_decision", (authorization.decision_ref,))
    if authorization.approved_revision is not None and authorization.approved_revision > current_revision:
        return RecoveryDecision(True, "higher_revision", (f"contract-revision:{authorization.approved_revision}",))
    return RecoveryDecision(False, "recovery_basis_missing")
