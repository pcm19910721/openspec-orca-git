"""一次硬停止原因是否应升级的无副作用决策动作。"""

from .domain import TaskState
from .stop_types import HardStopReason, StopAction, StopDecision


def evaluate_hard_stop(
    reason: HardStopReason, *, evidence_refs: tuple[str, ...] = ()
) -> StopDecision:
    """所有硬停止只升级并保留现场，绝不产生清理动作。"""
    return StopDecision(
        StopAction.ESCALATE,
        TaskState.ESCALATED,
        reason.value,
        tuple(("evidenceRef", item) for item in evidence_refs),
        retry_allowed=False,
        preserve_workspace=True,
        cleanup_actions=(),
    )
