"""单次路径操作的默认拒绝授权动作。"""

from .domain import Operation
from .path_policy import contains_path, is_path_denied, normalize_paths, normalize_relative_path, paths_overlap, PathPolicyError
from .scope_types import ResolvedPath, ScopeDecision, ScopeLock


def _validate_resolved_path(resolved: ResolvedPath) -> ScopeDecision | None:
    try:
        normalize_relative_path(resolved.requested_path)
    except PathPolicyError as exc:
        return ScopeDecision(False, "invalid_requested_path", str(exc), (resolved.requested_path,), True)
    if not resolved.within_workspace or resolved.workspace_relative_path is None:
        return ScopeDecision(False, "final_path_outside_workspace", "链接解析后的最终路径位于 workspace 之外", (resolved.requested_path,), True)
    try:
        normalized = normalize_relative_path(resolved.workspace_relative_path)
    except PathPolicyError as exc:
        return ScopeDecision(False, "invalid_final_path", str(exc), (resolved.requested_path,), True)
    if normalized != resolved.workspace_relative_path.replace("\\", "/"):
        return ScopeDecision(False, "final_path_not_normalized", "最终路径输入必须已规范化", (resolved.workspace_relative_path,), True)
    return None


def authorize_operation(
    lock: ScopeLock,
    operation: Operation,
    target: ResolvedPath,
    *,
    destination: ResolvedPath | None = None,
) -> ScopeDecision:
    """对一次操作做默认拒绝判断；不执行目标操作。"""
    if operation not in lock.allowed_operations:
        return ScopeDecision(False, "operation_not_allowed", f"未声明操作: {operation.value}", (), True)
    if operation is Operation.MOVE and destination is None:
        return ScopeDecision(False, "move_destination_required", "移动操作必须提供目标路径", (), True)
    paths = (target,) if destination is None else (target, destination)

    allowed_paths = normalize_paths(lock.allowed_paths)
    denied_paths = normalize_paths(lock.denied_paths)
    protected_paths = normalize_paths(lock.protected_paths)
    authorized_protected = normalize_paths(lock.authorized_protected_paths)
    final_paths: list[str] = []
    for index, resolved in enumerate(paths):
        invalid = _validate_resolved_path(resolved)
        if invalid is not None:
            return invalid
        final_path = normalize_relative_path(resolved.workspace_relative_path or "")
        final_paths.append(final_path)
        if is_path_denied(final_path, denied_paths):
            return ScopeDecision(False, "path_denied", "拒绝路径优先于允许路径", (final_path,), True)
        if index == 0 and operation in {Operation.DELETE, Operation.MOVE}:
            denied_descendants = tuple(path for path in denied_paths if contains_path(final_path, path))
            if denied_descendants:
                return ScopeDecision(False, "denied_subtree_affected", "破坏性操作将连带影响拒绝子树", denied_descendants, True)
        if not any(contains_path(allowed, final_path) for allowed in allowed_paths):
            return ScopeDecision(False, "path_not_allowed", "路径不在 Scope Lock 允许范围", (final_path,), True)
        if operation in {Operation.WRITE, Operation.DELETE, Operation.MOVE}:
            affected = tuple(path for path in protected_paths if paths_overlap(path, final_path))
            unauthorized = tuple(path for path in affected if not any(contains_path(allowed, path) for allowed in authorized_protected))
            if unauthorized:
                return ScopeDecision(False, "protected_baseline", "操作将触碰未明确授权修改的受保护基线", unauthorized, True)
    return ScopeDecision(True, "allowed", "操作在固定 Scope Lock 内获准", tuple(final_paths))
