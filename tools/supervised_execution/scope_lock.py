"""兼容外观；新代码应按路径、冲突、授权或扩围动作直接导入。"""

from .path_policy import PathPolicyError, normalize_relative_path
from .scope_analysis import analyze_task_scopes, analyze_write_scope_overlap
from .scope_authorization import authorize_operation
from .scope_expansion import authorize_scope_expansion
from .scope_types import (
    ParallelDecision,
    ResolvedPath,
    ScopeDecision,
    ScopeExpansionDecision,
    ScopeLock,
    ScopeOverlap,
    TaskWriteScope,
)

__all__ = [
    "ParallelDecision",
    "PathPolicyError",
    "ResolvedPath",
    "ScopeDecision",
    "ScopeExpansionDecision",
    "ScopeLock",
    "ScopeOverlap",
    "TaskWriteScope",
    "analyze_task_scopes",
    "analyze_write_scope_overlap",
    "authorize_operation",
    "authorize_scope_expansion",
    "normalize_relative_path",
]
