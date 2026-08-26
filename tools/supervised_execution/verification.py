"""按任务类型校验完成证据的纯策略。"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .domain import Diagnostic, TaskContract, ValidationKind, ValidationType


class EvidencePhase(str, Enum):
    RED = "red"
    GREEN = "green"
    BEFORE = "before"
    AFTER = "after"
    STRICT = "strict"
    MANUAL = "manual"


@dataclass(frozen=True)
class ValidationEvidence:
    evidence_id: str
    scenario_id: str
    source_id: str
    contract_revision: int
    phase: EvidencePhase
    sequence: int
    passed: bool
    exit_status: int | None
    summary: str


@dataclass(frozen=True)
class EvidenceWaiver:
    scenario_id: str
    contract_revision: int
    actor: str
    reason: str


@dataclass(frozen=True)
class VerificationDecision:
    accepted: bool
    diagnostics: tuple[Diagnostic, ...]


def _valid_waiver(
    scenario_id: str, revision: int, waivers: tuple[EvidenceWaiver, ...]
) -> bool:
    return any(
        waiver.scenario_id == scenario_id
        and waiver.contract_revision == revision
        and waiver.actor == "coordinator"
        and bool(waiver.reason.strip())
        for waiver in waivers
    )


def _successful(evidence: ValidationEvidence) -> bool:
    return evidence.passed and (
        evidence.exit_status is None or evidence.exit_status == 0
    )


def evaluate_validation_evidence(
    contract: TaskContract,
    evidence: tuple[ValidationEvidence, ...],
    *,
    waivers: tuple[EvidenceWaiver, ...] = (),
) -> VerificationDecision:
    """判断当前合同修订的全部场景是否具备任务类型要求的证据。"""
    diagnostics: list[Diagnostic] = []
    sources = {source.source_id: source for source in contract.validation_plan.sources}
    scenario_ids = {scenario.scenario_id for scenario in contract.acceptance_scenarios}
    applicable: dict[str, list[ValidationEvidence]] = {item: [] for item in scenario_ids}

    for item in evidence:
        field = f"evidence[{item.evidence_id}]"
        if item.contract_revision != contract.revision:
            diagnostics.append(
                Diagnostic("evidence_revision_mismatch", field, "证据未绑定当前合同修订")
            )
            continue
        source = sources.get(item.source_id)
        if source is None:
            diagnostics.append(Diagnostic("unknown_evidence_source", field, "证据来源未在验证计划声明"))
            continue
        if item.scenario_id not in scenario_ids or item.scenario_id not in source.scenario_ids:
            diagnostics.append(Diagnostic("evidence_scenario_mismatch", field, "证据来源未映射该场景"))
            continue
        applicable[item.scenario_id].append(item)

    validation_type = contract.validation_plan.validation_type
    for scenario in contract.acceptance_scenarios:
        scenario_id = scenario.scenario_id
        if _valid_waiver(scenario_id, contract.revision, waivers):
            continue
        items = applicable[scenario_id]
        field = f"acceptanceScenarios[{scenario_id}]"
        if validation_type in {
            ValidationType.BEHAVIOR_ADDITION,
            ValidationType.DEFECT_FIX,
        }:
            red = [
                item
                for item in items
                if item.phase is EvidencePhase.RED and not item.passed
            ]
            green = [
                item
                for item in items
                if item.phase is EvidencePhase.GREEN and _successful(item)
            ]
            if not red:
                diagnostics.append(Diagnostic("missing_red_evidence", field, "缺少目标场景的失败证据"))
            if not green:
                diagnostics.append(Diagnostic("missing_green_evidence", field, "缺少目标场景的通过证据"))
            if red and green and min(item.sequence for item in green) <= min(
                item.sequence for item in red
            ):
                diagnostics.append(Diagnostic("invalid_red_green_order", field, "失败证据必须早于通过证据"))
        elif validation_type is ValidationType.REFACTOR:
            before = [
                item
                for item in items
                if item.phase is EvidencePhase.BEFORE and _successful(item)
            ]
            after = [
                item
                for item in items
                if item.phase is EvidencePhase.AFTER and _successful(item)
            ]
            if not before:
                diagnostics.append(Diagnostic("missing_before_evidence", field, "缺少重构前通过证据"))
            if not after:
                diagnostics.append(Diagnostic("missing_after_evidence", field, "缺少重构后通过证据"))
            if before and after and min(item.sequence for item in after) <= min(
                item.sequence for item in before
            ):
                diagnostics.append(Diagnostic("invalid_refactor_order", field, "重构前证据必须早于重构后证据"))
        else:
            strict_or_manual = []
            for item in items:
                source = sources[item.source_id]
                if (
                    source.kind is ValidationKind.CHECKER
                    and item.phase is EvidencePhase.STRICT
                    and _successful(item)
                ) or (
                    source.kind is ValidationKind.MANUAL
                    and item.phase is EvidencePhase.MANUAL
                    and _successful(item)
                ):
                    strict_or_manual.append(item)
            if not strict_or_manual:
                diagnostics.append(
                    Diagnostic("missing_non_code_evidence", field, "缺少严格检查器或明确人工验收证据")
                )
    return VerificationDecision(not diagnostics, tuple(diagnostics))
