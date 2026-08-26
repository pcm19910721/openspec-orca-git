"""单个 Task Contract 的无副作用结构校验动作。"""

from __future__ import annotations

from collections.abc import Iterable, Set

from .domain import TASK_CONTRACT_SCHEMA_VERSION, Diagnostic, TaskContract, ValidationKind


def _nonempty(value: str, field: str, diagnostics: list[Diagnostic]) -> None:
    if not value.strip():
        diagnostics.append(Diagnostic("empty_value", field, "必须是非空字符串"))


def _unique_nonempty(
    values: Iterable[str], field: str, diagnostics: list[Diagnostic], *, require_values: bool
) -> None:
    items = tuple(values)
    if require_values and not items:
        diagnostics.append(Diagnostic("empty_collection", field, "不得为空"))
    seen: set[str] = set()
    for index, value in enumerate(items):
        _nonempty(value, f"{field}[{index}]", diagnostics)
        if value in seen:
            diagnostics.append(Diagnostic("duplicate_value", f"{field}[{index}]", f"重复值: {value}"))
        seen.add(value)


def validate_contract(
    contract: TaskContract, *, known_workspace_ids: Set[str] | None = None
) -> tuple[Diagnostic, ...]:
    """校验一个已解码合同，不读取 workspace 或执行任何命令。"""
    diagnostics: list[Diagnostic] = []
    if contract.schema_version != TASK_CONTRACT_SCHEMA_VERSION:
        diagnostics.append(Diagnostic("unsupported_schema", "schemaVersion", f"必须为 {TASK_CONTRACT_SCHEMA_VERSION}", (contract.task_id,)))
    for field, value in (("runId", contract.run_id), ("taskId", contract.task_id), ("changeId", contract.change_id), ("workspaceId", contract.workspace_id), ("objective", contract.objective)):
        _nonempty(value, field, diagnostics)
    if contract.revision < 1:
        diagnostics.append(Diagnostic("invalid_revision", "revision", "必须大于等于 1"))
    if known_workspace_ids is not None and contract.workspace_id not in known_workspace_ids:
        diagnostics.append(Diagnostic("unknown_workspace", "workspaceId", f"workspace 不存在: {contract.workspace_id}", (contract.task_id,)))

    _unique_nonempty(contract.non_goals, "nonGoals", diagnostics, require_values=True)
    _unique_nonempty(contract.depends_on, "dependsOn", diagnostics, require_values=False)
    _unique_nonempty(contract.allowed_paths, "allowedPaths", diagnostics, require_values=True)
    _unique_nonempty(contract.denied_paths, "deniedPaths", diagnostics, require_values=False)
    if not contract.allowed_operations:
        diagnostics.append(Diagnostic("empty_collection", "allowedOperations", "不得为空"))
    elif len(set(contract.allowed_operations)) != len(contract.allowed_operations):
        diagnostics.append(Diagnostic("duplicate_value", "allowedOperations", "操作类型不得重复"))

    if not contract.acceptance_scenarios:
        diagnostics.append(Diagnostic("empty_collection", "acceptanceScenarios", "不得为空"))
    scenario_ids: set[str] = set()
    for index, scenario in enumerate(contract.acceptance_scenarios):
        field = f"acceptanceScenarios[{index}]"
        _nonempty(scenario.scenario_id, f"{field}.id", diagnostics)
        _nonempty(scenario.description, f"{field}.description", diagnostics)
        if scenario.scenario_id in scenario_ids:
            diagnostics.append(Diagnostic("duplicate_scenario", f"{field}.id", f"重复场景: {scenario.scenario_id}"))
        scenario_ids.add(scenario.scenario_id)

    sources = contract.validation_plan.sources
    if not sources:
        diagnostics.append(Diagnostic("empty_collection", "validationPlan.sources", "不得为空"))
    source_ids: set[str] = set()
    mapped_scenarios: set[str] = set()
    for index, source in enumerate(sources):
        field = f"validationPlan.sources[{index}]"
        _nonempty(source.source_id, f"{field}.id", diagnostics)
        if source.source_id in source_ids:
            diagnostics.append(Diagnostic("duplicate_validation_source", f"{field}.id", f"重复来源: {source.source_id}"))
        source_ids.add(source.source_id)
        _unique_nonempty(source.scenario_ids, f"{field}.scenarioIds", diagnostics, require_values=True)
        for scenario_id in source.scenario_ids:
            if scenario_id not in scenario_ids:
                diagnostics.append(Diagnostic("unknown_scenario_reference", f"{field}.scenarioIds", f"引用未知场景: {scenario_id}"))
            else:
                mapped_scenarios.add(scenario_id)
        if source.kind in {ValidationKind.COMMAND, ValidationKind.CHECKER}:
            _unique_nonempty(source.command, f"{field}.command", diagnostics, require_values=True)
            _nonempty(source.cwd, f"{field}.cwd", diagnostics)
        elif source.command:
            diagnostics.append(Diagnostic("unexpected_command", f"{field}.command", "人工证据不得包含命令"))
        elif source.cwd != ".":
            diagnostics.append(Diagnostic("unexpected_cwd", f"{field}.cwd", "人工证据不得声明工作目录"))

    for index, scenario in enumerate(contract.acceptance_scenarios):
        if scenario.scenario_id not in mapped_scenarios:
            diagnostics.append(Diagnostic("scenario_without_evidence", f"acceptanceScenarios[{index}].id", f"场景没有证据来源: {scenario.scenario_id}", (contract.task_id,)))

    for field, value in (("budget.timeoutSeconds", contract.budget.timeout_seconds), ("budget.attemptLimit", contract.budget.attempt_limit), ("budget.repeatedFailureLimit", contract.budget.repeated_failure_limit), ("budget.maxChangedFiles", contract.budget.max_changed_files), ("budget.maxDiffLines", contract.budget.max_diff_lines)):
        if value < 1:
            diagnostics.append(Diagnostic("invalid_budget", field, "必须大于等于 1"))
    _unique_nonempty(contract.completion_evidence.required, "completionEvidence.required", diagnostics, require_values=True)
    return tuple(diagnostics)
