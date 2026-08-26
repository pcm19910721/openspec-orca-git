"""JSON 解码动作共享的字段级诊断原语。"""

from __future__ import annotations

import json
from enum import Enum
from typing import Any, Mapping

from .domain import ContractDecodeError, Diagnostic


def decode_object(
    value: Any,
    path: str,
    *,
    required: set[str],
    allowed: set[str],
    diagnostics: list[Diagnostic],
) -> Mapping[str, Any]:
    if not isinstance(value, dict):
        diagnostics.append(Diagnostic("invalid_type", path, "必须是对象"))
        return {}
    for key in sorted(required - value.keys()):
        diagnostics.append(Diagnostic("missing_field", f"{path}.{key}", "缺少必填字段"))
    for key in sorted(value.keys() - allowed):
        diagnostics.append(Diagnostic("unknown_field", f"{path}.{key}", "未知字段"))
    return value


def decode_string(value: Any, path: str, diagnostics: list[Diagnostic]) -> str:
    if not isinstance(value, str):
        diagnostics.append(Diagnostic("invalid_type", path, "必须是字符串"))
        return ""
    return value


def decode_integer(value: Any, path: str, diagnostics: list[Diagnostic]) -> int:
    if type(value) is not int:
        diagnostics.append(Diagnostic("invalid_type", path, "必须是整数"))
        return 0
    return value


def decode_strings(value: Any, path: str, diagnostics: list[Diagnostic]) -> tuple[str, ...]:
    if not isinstance(value, list):
        diagnostics.append(Diagnostic("invalid_type", path, "必须是字符串数组"))
        return ()
    return tuple(
        decode_string(item, f"{path}[{index}]", diagnostics)
        for index, item in enumerate(value)
    )


def decode_enum(
    enum_type: type[Enum], value: Any, path: str, diagnostics: list[Diagnostic]
) -> Enum:
    text = decode_string(value, path, diagnostics)
    try:
        return enum_type(text)
    except ValueError:
        allowed = ", ".join(item.value for item in enum_type)
        diagnostics.append(Diagnostic("invalid_value", path, f"允许值: {allowed}"))
        return next(iter(enum_type))


def decode_enums(
    enum_type: type[Enum], value: Any, path: str, diagnostics: list[Diagnostic]
) -> tuple[Enum, ...]:
    if not isinstance(value, list):
        diagnostics.append(Diagnostic("invalid_type", path, "必须是数组"))
        return ()
    return tuple(
        decode_enum(enum_type, item, f"{path}[{index}]", diagnostics)
        for index, item in enumerate(value)
    )


def decode_json(text: str) -> Any:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ContractDecodeError((Diagnostic("invalid_json", "$", str(exc)),)) from exc
