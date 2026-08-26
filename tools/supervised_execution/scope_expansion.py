"""Scope Lock 更高修订扩围的授权动作。"""

from .scope_types import ScopeExpansionDecision, ScopeLock


def authorize_scope_expansion(
    current: ScopeLock,
    candidate: ScopeLock,
    *,
    coordinator_authorized: bool,
) -> ScopeExpansionDecision:
    """仅允许 coordinator 发布的同 workspace 更高修订替换 Scope Lock。"""
    if current.workspace_id != candidate.workspace_id:
        return ScopeExpansionDecision(False, "workspace_changed", "扩围不得改变 workspace")
    if candidate.contract_revision <= current.contract_revision:
        return ScopeExpansionDecision(False, "higher_revision_required", "原地扩围被拒绝，必须发布更高修订")
    if not coordinator_authorized:
        return ScopeExpansionDecision(False, "coordinator_authorization_required", "缺少 coordinator 明确授权")
    return ScopeExpansionDecision(True, "authorized_revision", "coordinator 已授权更高合同修订")
