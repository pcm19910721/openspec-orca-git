#!/usr/bin/env python3
"""Starter Repository 的项目初始化、应用与验证工具（仅依赖标准库）。"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


STARTER_ROOT = Path(__file__).resolve().parents[1]
MIN_OPENSPEC_VERSION = (1, 10, 0)
CANONICAL_PROJECT_PATHS = (
    "AGENTS.md",
    "README.md",
    "control/projects.json",
    "control/README.md",
    "docs/README.md",
    "docs/architecture/README.md",
    "docs/architecture/supervised-execution-actions.md",
    "docs/development/README.md",
    "docs/operations/README.md",
    "docs/operations/orca-lifecycle.md",
    "docs/decisions/README.md",
    "docs/decisions/0001-control-manifest-format.md",
    "docs/decisions/0002-root-is-starter.md",
    "docs/requirements/README.md",
    "docs/changes/README.md",
    "openspec/config.yaml",
    "openspec/specs/project-governance/spec.md",
)
REQUIRED_PROJECT_PATHS = CANONICAL_PROJECT_PATHS
IDENTITY_PATHS = ("README.md", "openspec/config.yaml", "control/projects.json")
ALLOWED_KINDS = {"repository", "folder"}
ALLOWED_ROLES = {"owner", "coordinator", "worker", "reviewer", "observer"}
INVALID_PROJECT_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


class TemplateError(ValueError):
    """输入、清单或路径不安全时抛出。"""


def _safe_relative(value: Any, field: str, allow_dot: bool = False) -> str:
    if not isinstance(value, str) or not value.strip():
        raise TemplateError(f"{field} 必须是非空字符串")
    normalized = value.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or re.match(r"^[A-Za-z]:", normalized):
        raise TemplateError(f"{field} 必须是相对路径: {value}")
    if any(part in {"", ".."} for part in path.parts):
        raise TemplateError(f"{field} 不得包含空段或上级跳转: {value}")
    if str(path) == "." and not allow_dot:
        raise TemplateError(f"{field} 不得为当前目录")
    return str(path)


def validate_project_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        raise TemplateError("项目名不能为空")
    value = name.strip()
    if value in {".", ".."} or INVALID_PROJECT_CHARS.search(value):
        raise TemplateError(f"项目名包含非法字符: {name}")
    if len(value) > 100:
        raise TemplateError("项目名不得超过 100 个字符")
    return value


def project_id(name: str) -> str:
    slug = "".join(ch.lower() if ch.isalnum() else "-" for ch in name)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "project"


def validate_project_id(value: str | None, name: str) -> str:
    candidate = project_id(name) if value is None else value.strip()
    if not candidate or len(candidate) > 100:
        raise TemplateError("项目 ID 必须是 1 到 100 个字符")
    if not candidate[0].isalnum() or any(not (ch.isalnum() or ch in "-_.") for ch in candidate):
        raise TemplateError("项目 ID 必须以字母或数字开头，且只能包含字母、数字、点、下划线和连字符")
    return candidate


def _resolve_directory(path: str | Path, *, allow_starter_root: bool) -> Path:
    target = Path(path).expanduser().resolve(strict=False)
    anchor = Path(target.anchor).resolve(strict=False)
    if target == anchor:
        raise TemplateError("拒绝把驱动器或文件系统根目录作为目标")
    if not allow_starter_root and target == STARTER_ROOT:
        raise TemplateError("拒绝把 Starter 根目录作为应用目标；原地设置请使用 initialize")
    if target.exists() and not target.is_dir():
        raise TemplateError(f"目标不是目录: {target}")
    return target


def canonical_files() -> list[tuple[str, Path]]:
    files: list[tuple[str, Path]] = []
    for relative in CANONICAL_PROJECT_PATHS:
        source = STARTER_ROOT / relative
        if not source.is_file():
            raise TemplateError(f"根规范文件不存在: {relative}")
        files.append((relative, source))
    return files


def _render_identity(relative: str, text: str, name: str, identity: str) -> str:
    if relative == "README.md":
        lines = text.splitlines(keepends=True)
        if not lines or not lines[0].startswith("# "):
            raise TemplateError("README.md 缺少一级标题，无法初始化项目身份")
        newline = "\r\n" if lines[0].endswith("\r\n") else "\n"
        lines[0] = f"# {name}{newline}"
        return "".join(lines)
    if relative == "openspec/config.yaml":
        rendered, count = re.subn(r"(?m)^  Project: .*?$", f"  Project: {name}", text, count=1)
        if count != 1:
            raise TemplateError("openspec/config.yaml 缺少 Project 上下文")
        return rendered
    if relative == "control/projects.json":
        try:
            data = json.loads(text)
            data["portfolio"]["id"] = identity
            data["portfolio"]["name"] = name
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise TemplateError(f"control/projects.json 缺少项目身份结构: {exc}") from exc
        return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    return text


def _atomic_write(destination: Path, content: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(temp_name, destination)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def _plan_destination(
    destination: Path,
    rendered: str,
    relative: str,
    *,
    dry_run: bool,
    overwrite: bool,
) -> tuple[dict[str, str], bool]:
    if not destination.exists():
        return {"path": relative, "action": "would-create" if dry_run else "create"}, True
    if not destination.is_file():
        return {"path": relative, "action": "conflict", "reason": "目标是目录"}, False
    try:
        with destination.open("r", encoding="utf-8", newline="") as handle:
            current = handle.read()
    except UnicodeDecodeError:
        if overwrite:
            action = "would-overwrite" if dry_run else "overwrite"
            return {"path": relative, "action": action, "reason": "既有文件不是 UTF-8 文本"}, True
        return {"path": relative, "action": "conflict", "reason": "既有文件不是 UTF-8 文本"}, False
    if current == rendered:
        return {"path": relative, "action": "unchanged"}, False
    if overwrite:
        return {"path": relative, "action": "would-overwrite" if dry_run else "overwrite"}, True
    return {"path": relative, "action": "conflict", "reason": "默认不覆盖既有文件"}, False


def apply_templates(
    target_path: str | Path,
    project_name: str,
    *,
    dry_run: bool = False,
    overwrite: bool = False,
) -> dict[str, Any]:
    """从根规范文件白名单安全应用项目骨架。"""
    name = validate_project_name(project_name)
    identity = validate_project_id(None, name)
    target = _resolve_directory(target_path, allow_starter_root=False)
    actions: list[dict[str, str]] = []
    writes: list[tuple[Path, str]] = []

    for relative, source in canonical_files():
        destination = target / PurePosixPath(relative)
        try:
            destination.resolve(strict=False).relative_to(target)
        except ValueError as exc:
            raise TemplateError(f"规范文件目标越界: {relative}") from exc
        if relative == "AGENTS.md":
            with source.open("r", encoding="utf-8", newline="") as handle:
                source_text = handle.read()
        else:
            source_text = source.read_text(encoding="utf-8")
        rendered = _render_identity(relative, source_text, name, identity)
        action, should_write = _plan_destination(
            destination, rendered, relative, dry_run=dry_run, overwrite=overwrite
        )
        actions.append(action)
        if should_write:
            writes.append((destination, rendered))

    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
        for destination, content in writes:
            _atomic_write(destination, content)

    conflicts = sum(1 for item in actions if item["action"] == "conflict")
    return {
        "ok": conflicts == 0,
        "dryRun": dry_run,
        "target": str(target),
        "projectName": name,
        "projectId": identity,
        "conflicts": conflicts,
        "actions": actions,
    }


def initialize_project(
    root: str | Path,
    project_name: str,
    *,
    project_identity: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """在复制后的项目中只更新三个已知身份文件。"""
    name = validate_project_name(project_name)
    identity = validate_project_id(project_identity, name)
    root_path = _resolve_directory(root, allow_starter_root=True)
    actions: list[dict[str, str]] = []
    writes: list[tuple[Path, str]] = []

    for relative in IDENTITY_PATHS:
        destination = root_path / PurePosixPath(relative)
        if not destination.is_file():
            raise TemplateError(f"初始化所需文件不存在: {relative}")
        current = destination.read_text(encoding="utf-8")
        rendered = _render_identity(relative, current, name, identity)
        if current == rendered:
            actions.append({"path": relative, "action": "unchanged"})
        else:
            actions.append({"path": relative, "action": "would-update" if dry_run else "update"})
            writes.append((destination, rendered))

    manifest = json.loads(_render_identity(
        "control/projects.json",
        (root_path / "control/projects.json").read_text(encoding="utf-8"),
        name,
        identity,
    ))
    errors = validate_manifest(manifest, root_path)
    if errors:
        raise TemplateError("初始化后的项目清单无效: " + "; ".join(errors))

    if not dry_run:
        for destination, content in writes:
            _atomic_write(destination, content)

    return {
        "ok": True,
        "dryRun": dry_run,
        "root": str(root_path),
        "projectName": name,
        "projectId": identity,
        "actions": actions,
    }


def load_manifest(path: str | Path) -> dict[str, Any]:
    manifest_path = Path(path)
    try:
        value = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemplateError(f"无法读取项目清单 {manifest_path}: {exc}") from exc
    if not isinstance(value, dict):
        raise TemplateError("项目清单根节点必须是对象")
    return value


def validate_manifest(data: dict[str, Any], root: str | Path) -> list[str]:
    errors: list[str] = []
    root_path = Path(root).resolve(strict=False)
    if data.get("schemaVersion") != 1:
        errors.append("schemaVersion 必须为 1")

    portfolio = data.get("portfolio")
    if not isinstance(portfolio, dict):
        errors.append("portfolio 必须是对象")
    else:
        for key in ("id", "name", "docsEntry"):
            if not isinstance(portfolio.get(key), str) or not portfolio[key].strip():
                errors.append(f"portfolio.{key} 必须是非空字符串")
        if isinstance(portfolio.get("docsEntry"), str):
            try:
                _safe_relative(portfolio["docsEntry"], "portfolio.docsEntry")
            except TemplateError as exc:
                errors.append(str(exc))

    workspaces = data.get("workspaces")
    if not isinstance(workspaces, list) or not workspaces:
        errors.append("workspaces 必须是非空数组")
        return errors

    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    for index, workspace in enumerate(workspaces):
        prefix = f"workspaces[{index}]"
        if not isinstance(workspace, dict):
            errors.append(f"{prefix} 必须是对象")
            continue
        workspace_id = workspace.get("id")
        if not isinstance(workspace_id, str) or not workspace_id.strip():
            errors.append(f"{prefix}.id 必须是非空字符串")
        elif workspace_id in seen_ids:
            errors.append(f"{prefix}.id 重复: {workspace_id}")
        else:
            seen_ids.add(workspace_id)

        if workspace.get("kind") not in ALLOWED_KINDS:
            errors.append(f"{prefix}.kind 必须是 repository 或 folder")

        try:
            workspace_path = _safe_relative(workspace.get("path"), f"{prefix}.path", allow_dot=True)
            if workspace_path in seen_paths:
                errors.append(f"{prefix}.path 重复: {workspace_path}")
            seen_paths.add(workspace_path)
            (root_path / workspace_path).resolve(strict=False).relative_to(root_path)
        except (TemplateError, ValueError) as exc:
            errors.append(str(exc))

        roles = workspace.get("roles")
        if not isinstance(roles, list) or not roles:
            errors.append(f"{prefix}.roles 必须是非空数组")
        elif any(role not in ALLOWED_ROLES for role in roles):
            errors.append(f"{prefix}.roles 含未知角色，允许值: {', '.join(sorted(ALLOWED_ROLES))}")

        try:
            _safe_relative(workspace.get("docsEntry"), f"{prefix}.docsEntry")
        except TemplateError as exc:
            errors.append(str(exc))

        validations = workspace.get("validation")
        if not isinstance(validations, list):
            errors.append(f"{prefix}.validation 必须是数组")
        else:
            for command_index, item in enumerate(validations):
                command_prefix = f"{prefix}.validation[{command_index}]"
                if not isinstance(item, dict):
                    errors.append(f"{command_prefix} 必须是对象")
                    continue
                if not isinstance(item.get("name"), str) or not item["name"].strip():
                    errors.append(f"{command_prefix}.name 必须是非空字符串")
                command = item.get("command")
                if not isinstance(command, list) or not command or any(
                    not isinstance(argument, str) or not argument for argument in command
                ):
                    errors.append(f"{command_prefix}.command 必须是非空字符串数组")
                try:
                    _safe_relative(item.get("cwd", "."), f"{command_prefix}.cwd", allow_dot=True)
                except TemplateError as exc:
                    errors.append(str(exc))
    return errors


def _tool_version(command: str) -> tuple[str | None, str | None]:
    executable = shutil.which(command)
    if not executable:
        return None, None
    try:
        completed = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
    except OSError as exc:
        return executable, str(exc)
    return executable, (completed.stdout or completed.stderr).strip()


def status_report(root: str | Path, manifest: str | Path, *, run_openspec: bool = True) -> dict[str, Any]:
    root_path = Path(root).resolve(strict=False)
    errors: list[str] = []
    warnings: list[str] = []
    info: list[str] = []
    missing = [relative for relative in REQUIRED_PROJECT_PATHS if not (root_path / relative).is_file()]
    if missing:
        errors.append("缺少必要文件: " + ", ".join(missing))

    manifest_path = Path(manifest)
    if not manifest_path.is_absolute():
        manifest_path = root_path / manifest_path
    try:
        errors.extend(validate_manifest(load_manifest(manifest_path), root_path))
    except TemplateError as exc:
        errors.append(str(exc))

    openspec_exe, openspec_version = _tool_version("openspec")
    if not openspec_exe:
        errors.append("未找到 OpenSpec CLI；请先安装受支持版本（最低 1.10.0）")
    else:
        match = re.search(r"(\d+)\.(\d+)\.(\d+)", openspec_version or "")
        if not match or tuple(map(int, match.groups())) < MIN_OPENSPEC_VERSION:
            errors.append(f"OpenSpec 版本过低或无法识别: {openspec_version!r}")
        else:
            info.append(f"OpenSpec: {openspec_version}")
        if run_openspec and (root_path / "openspec").is_dir():
            completed = subprocess.run(
                [openspec_exe, "validate", "--all", "--strict", "--no-interactive"],
                cwd=root_path,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
                check=False,
            )
            output = (completed.stdout + completed.stderr).strip()
            if completed.returncode:
                errors.append("OpenSpec 严格校验失败: " + output)
            else:
                info.append("OpenSpec 严格校验通过")

    orca_exe, _ = _tool_version("orca")
    if orca_exe:
        info.append("Orca CLI: 可用")
    else:
        warnings.append("未找到 Orca CLI；规格与本地验证仍可工作，受监督派发功能暂不可用")

    gemini_exe, _ = _tool_version("gemini")
    if gemini_exe:
        info.append("Gemini CLI: 已安装（可选适配器）")
    else:
        info.append("Gemini CLI: 未安装（允许的可选状态）")

    return {
        "ok": not errors,
        "root": str(root_path),
        "manifest": str(manifest_path),
        "errors": errors,
        "warnings": warnings,
        "info": info,
    }


def _print_report(report: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    print("通过" if report.get("ok") else "失败")
    for label, key in (("信息", "info"), ("警告", "warnings"), ("错误", "errors")):
        for item in report.get(key, []):
            print(f"[{label}] {item}")
    for action in report.get("actions", []):
        print(f"[{action['action']}] {action['path']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OpenSpec + Orca Starter Repository 工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    apply_parser = subparsers.add_parser("apply", help="把根规范文件安全应用到目标目录")
    apply_parser.add_argument("--target", required=True)
    apply_parser.add_argument("--project-name", required=True)
    apply_parser.add_argument("--dry-run", action="store_true")
    apply_parser.add_argument("--overwrite", action="store_true")
    apply_parser.add_argument("--json", action="store_true")

    initialize_parser = subparsers.add_parser("initialize", help="原地初始化复制后的项目身份")
    initialize_parser.add_argument("--root", required=True)
    initialize_parser.add_argument("--project-name", required=True)
    initialize_parser.add_argument("--project-id")
    initialize_parser.add_argument("--dry-run", action="store_true")
    initialize_parser.add_argument("--json", action="store_true")

    manifest_parser = subparsers.add_parser("validate-manifest", help="验证多项目清单")
    manifest_parser.add_argument("--manifest", required=True)
    manifest_parser.add_argument("--root", required=True)
    manifest_parser.add_argument("--json", action="store_true")

    status_parser = subparsers.add_parser("status", help="检查项目结构、工具与映射")
    status_parser.add_argument("--root", required=True)
    status_parser.add_argument("--manifest", default="control/projects.json")
    status_parser.add_argument("--skip-openspec-validation", action="store_true")
    status_parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "apply":
            report = apply_templates(
                args.target, args.project_name, dry_run=args.dry_run, overwrite=args.overwrite
            )
        elif args.command == "initialize":
            report = initialize_project(
                args.root,
                args.project_name,
                project_identity=args.project_id,
                dry_run=args.dry_run,
            )
        elif args.command == "validate-manifest":
            errors = validate_manifest(load_manifest(args.manifest), args.root)
            report = {"ok": not errors, "errors": errors, "warnings": [], "info": []}
        else:
            report = status_report(
                args.root, args.manifest, run_openspec=not args.skip_openspec_validation
            )
    except (TemplateError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        report = {"ok": False, "errors": [str(exc)], "warnings": [], "info": []}
    _print_report(report, getattr(args, "json", False))
    return 0 if report.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
