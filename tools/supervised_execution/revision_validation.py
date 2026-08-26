"""Task Contract 修订关系的无副作用校验动作。"""

from .domain import Diagnostic, TaskContract


def validate_revision(
    candidate: TaskContract,
    previous: TaskContract,
    *,
    previous_dispatched: bool,
) -> tuple[Diagnostic, ...]:
    diagnostics: list[Diagnostic] = []
    if candidate.run_id != previous.run_id or candidate.task_id != previous.task_id:
        diagnostics.append(Diagnostic("revision_identity_mismatch", "taskId", "修订必须属于同一 Run ID 和 Task ID", (previous.task_id, candidate.task_id)))
        return tuple(diagnostics)
    if candidate.revision < previous.revision:
        diagnostics.append(Diagnostic("revision_regression", "revision", f"修订号不得从 {previous.revision} 倒退到 {candidate.revision}", (candidate.task_id,)))
    if previous_dispatched and candidate.revision == previous.revision and candidate.to_dict() != previous.to_dict():
        diagnostics.append(Diagnostic("immutable_dispatched_revision", "revision", "已派发修订发生变化，必须发布更高修订", (candidate.task_id,)))
    return tuple(diagnostics)
