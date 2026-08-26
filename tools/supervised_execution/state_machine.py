"""兼容外观；状态转换、恢复和审计追加已拆成独立动作。"""

from .audit_log import append_audit_event
from .lifecycle_types import RecoveryAuthorization, RecoveryDecision, TransitionRequest, TransitionResult
from .recovery_policy import evaluate_recovery
from .transition_policy import transition_task

__all__ = [
    "RecoveryAuthorization",
    "RecoveryDecision",
    "TransitionRequest",
    "TransitionResult",
    "append_audit_event",
    "evaluate_recovery",
    "transition_task",
]
