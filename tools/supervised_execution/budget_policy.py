"""一次预算快照是否应暂停的无副作用决策动作。"""

from .domain import Budget, TaskState
from .stop_types import BudgetUsage, StopAction, StopDecision


def _pause(reason: str, evidence: tuple[tuple[str, str], ...]) -> StopDecision:
    return StopDecision(StopAction.PAUSE, TaskState.PAUSED, reason, evidence, retry_allowed=False, preserve_workspace=True)


def evaluate_budget_stop(budget: Budget, usage: BudgetUsage) -> StopDecision:
    """在预算边界返回暂停；不重试、不执行清理。"""
    if not usage.dependencies_satisfied:
        return _pause("dependency_not_satisfied", (("dependenciesSatisfied", "false"),))
    if usage.elapsed_seconds >= budget.timeout_seconds:
        return _pause("timeout_exhausted", (("elapsedSeconds", str(usage.elapsed_seconds)),))
    if usage.attempts >= budget.attempt_limit:
        return _pause("attempt_limit_reached", (("attempts", str(usage.attempts)),))
    for fingerprint, count in usage.repeated_failures:
        if count >= budget.repeated_failure_limit:
            return _pause("repeated_failure_limit_reached", (("failureFingerprint", fingerprint), ("failureCount", str(count))))
    if usage.changed_files > budget.max_changed_files:
        return _pause("changed_files_exceeded", (("changedFiles", str(usage.changed_files)),))
    if usage.diff_lines > budget.max_diff_lines:
        return _pause("diff_lines_exceeded", (("diffLines", str(usage.diff_lines)),))
    return StopDecision(StopAction.CONTINUE, None, "within_budget", (), retry_allowed=True, preserve_workspace=True)
