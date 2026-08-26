"""Task Contract 与 JSON 之间的单一编解码动作。"""

from __future__ import annotations

import json
from typing import Any

from .decoding import decode_enum, decode_enums, decode_integer, decode_json, decode_object, decode_string, decode_strings
from .domain import AcceptanceScenario, Budget, CompletionEvidence, ContractDecodeError, Diagnostic, Operation, TaskContract, ValidationKind, ValidationPlan, ValidationSource, ValidationType


def _decode_scenarios(value: Any, diagnostics: list[Diagnostic]) -> tuple[AcceptanceScenario, ...]:
    path = "$.acceptanceScenarios"
    if not isinstance(value, list):
        diagnostics.append(Diagnostic("invalid_type", path, "必须是对象数组"))
        return ()
    result: list[AcceptanceScenario] = []
    for index, item in enumerate(value):
        item_path = f"{path}[{index}]"
        data = decode_object(item, item_path, required={"id", "description"}, allowed={"id", "description"}, diagnostics=diagnostics)
        result.append(AcceptanceScenario(decode_string(data.get("id"), f"{item_path}.id", diagnostics), decode_string(data.get("description"), f"{item_path}.description", diagnostics)))
    return tuple(result)


def _decode_validation_plan(value: Any, diagnostics: list[Diagnostic]) -> ValidationPlan:
    path = "$.validationPlan"
    data = decode_object(value, path, required={"changeType", "sources"}, allowed={"changeType", "sources"}, diagnostics=diagnostics)
    validation_type = decode_enum(ValidationType, data.get("changeType"), f"{path}.changeType", diagnostics)
    source_value = data.get("sources")
    if not isinstance(source_value, list):
        diagnostics.append(Diagnostic("invalid_type", f"{path}.sources", "必须是对象数组"))
        source_value = []
    sources: list[ValidationSource] = []
    for index, item in enumerate(source_value):
        item_path = f"{path}.sources[{index}]"
        source = decode_object(item, item_path, required={"id", "kind", "scenarioIds"}, allowed={"id", "kind", "scenarioIds", "command", "cwd"}, diagnostics=diagnostics)
        sources.append(ValidationSource(
            source_id=decode_string(source.get("id"), f"{item_path}.id", diagnostics),
            kind=decode_enum(ValidationKind, source.get("kind"), f"{item_path}.kind", diagnostics),
            scenario_ids=decode_strings(source.get("scenarioIds"), f"{item_path}.scenarioIds", diagnostics),
            command=decode_strings(source.get("command", []), f"{item_path}.command", diagnostics),
            cwd=decode_string(source.get("cwd", "."), f"{item_path}.cwd", diagnostics),
        ))
    return ValidationPlan(validation_type=validation_type, sources=tuple(sources))


def _decode_budget(value: Any, diagnostics: list[Diagnostic]) -> Budget:
    path = "$.budget"
    fields = {"timeoutSeconds", "attemptLimit", "repeatedFailureLimit", "maxChangedFiles", "maxDiffLines"}
    data = decode_object(value, path, required=fields, allowed=fields, diagnostics=diagnostics)
    return Budget(
        timeout_seconds=decode_integer(data.get("timeoutSeconds"), f"{path}.timeoutSeconds", diagnostics),
        attempt_limit=decode_integer(data.get("attemptLimit"), f"{path}.attemptLimit", diagnostics),
        repeated_failure_limit=decode_integer(data.get("repeatedFailureLimit"), f"{path}.repeatedFailureLimit", diagnostics),
        max_changed_files=decode_integer(data.get("maxChangedFiles"), f"{path}.maxChangedFiles", diagnostics),
        max_diff_lines=decode_integer(data.get("maxDiffLines"), f"{path}.maxDiffLines", diagnostics),
    )


def _decode_completion_evidence(value: Any, diagnostics: list[Diagnostic]) -> CompletionEvidence:
    path = "$.completionEvidence"
    data = decode_object(value, path, required={"required"}, allowed={"required"}, diagnostics=diagnostics)
    return CompletionEvidence(decode_strings(data.get("required"), f"{path}.required", diagnostics))


def task_contract_from_dict(value: Any) -> TaskContract:
    diagnostics: list[Diagnostic] = []
    fields = {"schemaVersion", "runId", "taskId", "revision", "changeId", "workspaceId", "objective", "nonGoals", "dependsOn", "allowedPaths", "deniedPaths", "allowedOperations", "acceptanceScenarios", "validationPlan", "budget", "completionEvidence"}
    data = decode_object(value, "$", required=fields, allowed=fields, diagnostics=diagnostics)
    contract = TaskContract(
        schema_version=decode_integer(data.get("schemaVersion"), "$.schemaVersion", diagnostics),
        run_id=decode_string(data.get("runId"), "$.runId", diagnostics),
        task_id=decode_string(data.get("taskId"), "$.taskId", diagnostics),
        revision=decode_integer(data.get("revision"), "$.revision", diagnostics),
        change_id=decode_string(data.get("changeId"), "$.changeId", diagnostics),
        workspace_id=decode_string(data.get("workspaceId"), "$.workspaceId", diagnostics),
        objective=decode_string(data.get("objective"), "$.objective", diagnostics),
        non_goals=decode_strings(data.get("nonGoals"), "$.nonGoals", diagnostics),
        depends_on=decode_strings(data.get("dependsOn"), "$.dependsOn", diagnostics),
        allowed_paths=decode_strings(data.get("allowedPaths"), "$.allowedPaths", diagnostics),
        denied_paths=decode_strings(data.get("deniedPaths"), "$.deniedPaths", diagnostics),
        allowed_operations=decode_enums(Operation, data.get("allowedOperations"), "$.allowedOperations", diagnostics),
        acceptance_scenarios=_decode_scenarios(data.get("acceptanceScenarios"), diagnostics),
        validation_plan=_decode_validation_plan(data.get("validationPlan"), diagnostics),
        budget=_decode_budget(data.get("budget"), diagnostics),
        completion_evidence=_decode_completion_evidence(data.get("completionEvidence"), diagnostics),
    )
    if diagnostics:
        raise ContractDecodeError(tuple(diagnostics))
    return contract


def task_contract_from_json(text: str) -> TaskContract:
    return task_contract_from_dict(decode_json(text))


def task_contract_to_json(contract: TaskContract) -> str:
    return json.dumps(contract.to_dict(), ensure_ascii=False, indent=2) + "\n"
