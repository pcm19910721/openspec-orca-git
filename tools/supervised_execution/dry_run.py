"""合同校验 dry-run：只读输入并输出诊断、依赖环和范围冲突。"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .adapters.manifest import load_manifest
from .contract_codec import task_contract_from_dict
from .dependency_validation import validate_contract_set
from .domain import ContractDecodeError, Diagnostic, Operation, TaskContract
from .path_policy import PathPolicyError, normalize_relative_path
from .scope_analysis import analyze_task_scopes
from .scope_types import ParallelDecision, TaskWriteScope


@dataclass(frozen=True)
class DryRunReport:
    diagnostics: tuple[Diagnostic, ...]
    dependency_cycles: tuple[tuple[str, ...], ...]
    scope_conflicts: tuple[tuple[str, str, tuple[str, ...]], ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "diagnostics": [
                {
                    "code": item.code,
                    "field": item.field,
                    "message": item.message,
                    "taskIds": list(item.task_ids),
                }
                for item in self.diagnostics
            ],
            "dependencyCycles": [list(item) for item in self.dependency_cycles],
            "scopeConflicts": [
                {"taskIds": [left, right], "paths": list(paths)}
                for left, right, paths in self.scope_conflicts
            ],
        }


def dry_run_contracts(
    contracts: tuple[TaskContract, ...], *, known_workspace_ids: frozenset[str] | None = None
) -> DryRunReport:
    diagnostics = list(
        validate_contract_set(contracts, known_workspace_ids=known_workspace_ids)
    )
    valid_scope_paths: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {}
    for contract in contracts:
        allowed: list[str] = []
        denied: list[str] = []
        for field, values, destination in (
            ("allowedPaths", contract.allowed_paths, allowed),
            ("deniedPaths", contract.denied_paths, denied),
        ):
            for index, value in enumerate(values):
                try:
                    destination.append(normalize_relative_path(value))
                except PathPolicyError as exc:
                    diagnostics.append(
                        Diagnostic(
                            "invalid_scope_path",
                            f"{field}[{index}]",
                            str(exc),
                            (contract.task_id,),
                        )
                    )
        valid_scope_paths[contract.task_id] = (tuple(allowed), tuple(denied))
    diagnostic_tuple = tuple(diagnostics)
    cycles = tuple(
        item.task_ids for item in diagnostic_tuple if item.code == "dependency_cycle"
    )
    write_operations = {
        Operation.WRITE,
        Operation.CREATE,
        Operation.DELETE,
        Operation.MOVE,
    }
    scopes = tuple(
        TaskWriteScope(
            contract.task_id,
            valid_scope_paths[contract.task_id][0]
            if write_operations.intersection(contract.allowed_operations)
            else (),
            valid_scope_paths[contract.task_id][1],
            contract.depends_on,
        )
        for contract in contracts
    )
    conflicts = tuple(
        (item.left_task_id, item.right_task_id, item.paths)
        for item in analyze_task_scopes(scopes)
        if item.decision is ParallelDecision.CONFLICT
    )
    return DryRunReport(diagnostic_tuple, cycles, conflicts)


def dry_run_files(contract_path: str | Path, manifest_path: str | Path) -> DryRunReport:
    data = json.loads(Path(contract_path).read_text(encoding="utf-8"))
    values = data if isinstance(data, list) else [data]
    contracts: list[TaskContract] = []
    diagnostics: list[Diagnostic] = []
    for index, value in enumerate(values):
        try:
            contracts.append(task_contract_from_dict(value))
        except ContractDecodeError as exc:
            diagnostics.extend(
                Diagnostic(item.code, f"contracts[{index}]{item.field[1:]}", item.message, item.task_ids)
                for item in exc.diagnostics
            )
    manifest = load_manifest(manifest_path)
    report = dry_run_contracts(tuple(contracts), known_workspace_ids=manifest.workspace_ids)
    return DryRunReport(tuple(diagnostics) + report.diagnostics, report.dependency_cycles, report.scope_conflicts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="只读校验 Task Contract")
    parser.add_argument("contracts", help="单个合同或合同数组 JSON")
    parser.add_argument("--manifest", default="control/projects.json")
    args = parser.parse_args(argv)
    try:
        report = dry_run_files(args.contracts, args.manifest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"diagnostics": [{"code": "input_error", "message": str(exc)}], "dependencyCycles": [], "scopeConflicts": []}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    return 0 if not report.diagnostics and not report.scope_conflicts else 1


if __name__ == "__main__":
    raise SystemExit(main())
