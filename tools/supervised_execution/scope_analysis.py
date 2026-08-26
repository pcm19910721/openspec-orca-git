"""Task 可写范围冲突的无副作用分析动作。"""

from __future__ import annotations

from collections.abc import Mapping

from .path_policy import contains_path, is_path_denied, normalize_paths, paths_overlap
from .scope_types import ParallelDecision, ScopeOverlap, TaskWriteScope


def _depends_on(
    task_id: str,
    possible_dependency: str,
    dependency_map: Mapping[str, tuple[str, ...]],
    seen: frozenset[str] = frozenset(),
) -> bool:
    if task_id in seen:
        return False
    next_seen = seen | {task_id}
    dependencies = dependency_map.get(task_id, ())
    if possible_dependency in dependencies:
        return True
    return any(
        _depends_on(dependency, possible_dependency, dependency_map, next_seen)
        for dependency in dependencies
    )


def analyze_write_scope_overlap(
    left: TaskWriteScope,
    right: TaskWriteScope,
    *,
    dependency_map: Mapping[str, tuple[str, ...]] | None = None,
) -> ScopeOverlap:
    """判断两个任务可并行、必须串行或存在未串行化冲突。"""
    left_allowed = normalize_paths(left.allowed_paths)
    right_allowed = normalize_paths(right.allowed_paths)
    left_denied = normalize_paths(left.denied_paths)
    right_denied = normalize_paths(right.denied_paths)
    conflicts: set[str] = set()
    for left_path in left_allowed:
        for right_path in right_allowed:
            if not paths_overlap(left_path, right_path):
                continue
            candidate = right_path if contains_path(left_path, right_path) else left_path
            if is_path_denied(candidate, left_denied) or is_path_denied(candidate, right_denied):
                continue
            conflicts.add(candidate)

    paths = tuple(sorted(conflicts))
    if not paths:
        decision = ParallelDecision.PARALLEL
    else:
        dependencies = dict(dependency_map or {})
        dependencies.setdefault(left.task_id, left.depends_on)
        dependencies.setdefault(right.task_id, right.depends_on)
        ordered = _depends_on(left.task_id, right.task_id, dependencies) or _depends_on(
            right.task_id, left.task_id, dependencies
        )
        decision = ParallelDecision.SERIALIZED if ordered else ParallelDecision.CONFLICT
    return ScopeOverlap(left.task_id, right.task_id, paths, decision)


def analyze_task_scopes(scopes: tuple[TaskWriteScope, ...]) -> tuple[ScopeOverlap, ...]:
    dependency_map = {scope.task_id: scope.depends_on for scope in scopes}
    return tuple(
        analyze_write_scope_overlap(left, right, dependency_map=dependency_map)
        for index, left in enumerate(scopes)
        for right in scopes[index + 1 :]
    )
