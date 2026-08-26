"""受监督执行共享的不可变领域值；不包含策略或外部访问。"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


TASK_CONTRACT_SCHEMA_VERSION = 1
AUDIT_EVENT_SCHEMA_VERSION = 1


class Operation(str, Enum):
    READ = "read"
    WRITE = "write"
    CREATE = "create"
    DELETE = "delete"
    MOVE = "move"
    EXECUTE = "execute"


class ValidationType(str, Enum):
    BEHAVIOR_ADDITION = "behavior-addition"
    DEFECT_FIX = "defect-fix"
    REFACTOR = "refactor"
    NON_CODE = "non-code"


class ValidationKind(str, Enum):
    COMMAND = "command"
    CHECKER = "checker"
    MANUAL = "manual"


class TaskState(str, Enum):
    DRAFT = "DRAFT"
    READY = "READY"
    DISPATCHED = "DISPATCHED"
    RUNNING = "RUNNING"
    VERIFYING = "VERIFYING"
    PAUSED = "PAUSED"
    ESCALATED = "ESCALATED"
    DONE = "DONE"
    ABORTED = "ABORTED"


@dataclass(frozen=True)
class Diagnostic:
    code: str
    field: str
    message: str
    task_ids: tuple[str, ...] = ()


class ContractDecodeError(ValueError):
    """JSON 结构无法解码为领域模型。"""

    def __init__(self, diagnostics: tuple[Diagnostic, ...]):
        self.diagnostics = diagnostics
        summary = "; ".join(f"{item.field}: {item.message}" for item in diagnostics)
        super().__init__(summary)


@dataclass(frozen=True)
class AcceptanceScenario:
    scenario_id: str
    description: str

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.scenario_id, "description": self.description}


@dataclass(frozen=True)
class ValidationSource:
    source_id: str
    kind: ValidationKind
    scenario_ids: tuple[str, ...]
    command: tuple[str, ...] = ()
    cwd: str = "."

    def to_dict(self) -> dict[str, Any]:
        value: dict[str, Any] = {
            "id": self.source_id,
            "kind": self.kind.value,
            "scenarioIds": list(self.scenario_ids),
        }
        if self.command:
            value["command"] = list(self.command)
            value["cwd"] = self.cwd
        return value


@dataclass(frozen=True)
class ValidationPlan:
    validation_type: ValidationType
    sources: tuple[ValidationSource, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "changeType": self.validation_type.value,
            "sources": [source.to_dict() for source in self.sources],
        }


@dataclass(frozen=True)
class Budget:
    timeout_seconds: int
    attempt_limit: int
    repeated_failure_limit: int
    max_changed_files: int
    max_diff_lines: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "timeoutSeconds": self.timeout_seconds,
            "attemptLimit": self.attempt_limit,
            "repeatedFailureLimit": self.repeated_failure_limit,
            "maxChangedFiles": self.max_changed_files,
            "maxDiffLines": self.max_diff_lines,
        }


@dataclass(frozen=True)
class CompletionEvidence:
    required: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"required": list(self.required)}


@dataclass(frozen=True)
class TaskContract:
    schema_version: int
    run_id: str
    task_id: str
    revision: int
    change_id: str
    workspace_id: str
    objective: str
    non_goals: tuple[str, ...]
    depends_on: tuple[str, ...]
    allowed_paths: tuple[str, ...]
    denied_paths: tuple[str, ...]
    allowed_operations: tuple[Operation, ...]
    acceptance_scenarios: tuple[AcceptanceScenario, ...]
    validation_plan: ValidationPlan
    budget: Budget
    completion_evidence: CompletionEvidence

    def to_dict(self) -> dict[str, Any]:
        return {
            "schemaVersion": self.schema_version,
            "runId": self.run_id,
            "taskId": self.task_id,
            "revision": self.revision,
            "changeId": self.change_id,
            "workspaceId": self.workspace_id,
            "objective": self.objective,
            "nonGoals": list(self.non_goals),
            "dependsOn": list(self.depends_on),
            "allowedPaths": list(self.allowed_paths),
            "deniedPaths": list(self.denied_paths),
            "allowedOperations": [item.value for item in self.allowed_operations],
            "acceptanceScenarios": [item.to_dict() for item in self.acceptance_scenarios],
            "validationPlan": self.validation_plan.to_dict(),
            "budget": self.budget.to_dict(),
            "completionEvidence": self.completion_evidence.to_dict(),
        }


@dataclass(frozen=True)
class AuditEvent:
    schema_version: int
    event_id: str
    occurred_at: str
    actor: str
    run_id: str
    task_id: str
    contract_revision: int
    from_state: TaskState
    to_state: TaskState
    reason: str
    evidence_refs: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schemaVersion": self.schema_version,
            "eventId": self.event_id,
            "occurredAt": self.occurred_at,
            "actor": self.actor,
            "runId": self.run_id,
            "taskId": self.task_id,
            "contractRevision": self.contract_revision,
            "fromState": self.from_state.value,
            "toState": self.to_state.value,
            "reason": self.reason,
            "evidenceRefs": list(self.evidence_refs),
        }
