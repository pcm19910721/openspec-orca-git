"""Task 集合身份、修订和依赖图的组合校验动作。"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Set

from .contract_validation import validate_contract
from .domain import Diagnostic, TaskContract
from .revision_validation import validate_revision


def validate_contract_set(
    contracts: Iterable[TaskContract],
    *,
    known_workspace_ids: Set[str] | None = None,
    previous_by_task: Mapping[str, TaskContract] | None = None,
    dispatched_task_ids: Set[str] | None = None,
) -> tuple[Diagnostic, ...]:
    """校验一批待派发合同及其依赖，不访问任何外部状态。"""
    items = tuple(contracts)
    diagnostics: list[Diagnostic] = []
    by_task: dict[str, TaskContract] = {}
    for contract in items:
        diagnostics.extend(validate_contract(contract, known_workspace_ids=known_workspace_ids))
        if contract.task_id in by_task:
            diagnostics.append(Diagnostic("duplicate_task_id", "taskId", f"Task ID 重复: {contract.task_id}", (contract.task_id,)))
        else:
            by_task[contract.task_id] = contract

    previous_by_task = previous_by_task or {}
    dispatched_task_ids = dispatched_task_ids or set()
    for task_id, contract in by_task.items():
        previous = previous_by_task.get(task_id)
        if previous is not None:
            diagnostics.extend(validate_revision(contract, previous, previous_dispatched=task_id in dispatched_task_ids))

    for contract in by_task.values():
        for dependency in contract.depends_on:
            if dependency not in by_task:
                diagnostics.append(Diagnostic("missing_dependency", "dependsOn", f"依赖 Task 不存在: {dependency}", (contract.task_id, dependency)))

    cycle = find_dependency_cycle(by_task)
    if cycle:
        diagnostics.append(Diagnostic("dependency_cycle", "dependsOn", "依赖形成循环: " + " -> ".join(cycle), cycle))
    return tuple(diagnostics)


def find_dependency_cycle(contracts: Mapping[str, TaskContract]) -> tuple[str, ...]:
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(task_id: str) -> tuple[str, ...]:
        state[task_id] = 1
        stack.append(task_id)
        for dependency in contracts[task_id].depends_on:
            if dependency not in contracts:
                continue
            if state.get(dependency, 0) == 0:
                found = visit(dependency)
                if found:
                    return found
            elif state.get(dependency) == 1:
                start = stack.index(dependency)
                return tuple(stack[start:] + [dependency])
        stack.pop()
        state[task_id] = 2
        return ()

    for task_id in contracts:
        if state.get(task_id, 0) == 0:
            found = visit(task_id)
            if found:
                return found
    return ()
