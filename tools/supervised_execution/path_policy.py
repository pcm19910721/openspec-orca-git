"""Workspace 相对路径的规范化与关系判断动作。"""

from __future__ import annotations

import re


class PathPolicyError(ValueError):
    """路径不能表示为 workspace 相对规范化路径。"""


_WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:($|/)")


def normalize_relative_path(value: str) -> str:
    """规范化纯文本路径；不解析链接，也不访问文件系统。"""
    if not isinstance(value, str) or not value.strip():
        raise PathPolicyError("路径必须是非空字符串")
    text = value.replace("\\", "/")
    if text.startswith("/") or text.startswith("//") or _WINDOWS_DRIVE.match(text):
        raise PathPolicyError("绝对路径不允许")
    parts: list[str] = []
    for part in text.split("/"):
        if part in {"", "."}:
            continue
        if part == "..":
            raise PathPolicyError("上级跳转不允许")
        parts.append(part)
    return "/".join(parts) or "."


def contains_path(parent: str, child: str) -> bool:
    return parent == "." or child == parent or child.startswith(parent + "/")


def paths_overlap(left: str, right: str) -> bool:
    return contains_path(left, right) or contains_path(right, left)


def is_path_denied(path: str, denied_paths: tuple[str, ...]) -> bool:
    return any(contains_path(denied, path) for denied in denied_paths)


def normalize_paths(paths: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(normalize_relative_path(path) for path in paths)
