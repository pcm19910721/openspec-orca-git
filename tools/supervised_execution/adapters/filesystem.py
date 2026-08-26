"""只读最终路径解析适配器。"""

from __future__ import annotations

from pathlib import Path

from ..path_policy import PathPolicyError, normalize_relative_path
from ..scope_types import ResolvedPath


class FilesystemPathResolver:
    """解析链接后的最终路径，但从不创建、修改或删除目标。"""

    def resolve_final_path(self, workspace_root_ref: str, requested_path: str) -> ResolvedPath:
        try:
            relative = normalize_relative_path(requested_path)
        except PathPolicyError:
            return ResolvedPath(requested_path, None, False)
        root = Path(workspace_root_ref).resolve(strict=True)
        target = (root / relative).resolve(strict=False)
        try:
            final_relative = target.relative_to(root).as_posix() or "."
        except ValueError:
            return ResolvedPath(requested_path, None, False)
        return ResolvedPath(requested_path, final_relative, True)
