"""领域内核依赖的外部能力端口；这里只定义接口，不实现副作用。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from .domain import AuditEvent
from .scope_types import ResolvedPath
from .verification import ValidationEvidence


@dataclass(frozen=True)
class WorkspaceResolution:
    workspace_id: str
    root_ref: str
    source_ref: str


@dataclass(frozen=True)
class BaselineEntry:
    relative_path: str
    content_ref: str


@runtime_checkable
class WorkspaceResolver(Protocol):
    def resolve_workspace(self, workspace_id: str) -> WorkspaceResolution:
        ...


@runtime_checkable
class FinalPathResolver(Protocol):
    def resolve_final_path(self, workspace_root_ref: str, requested_path: str) -> ResolvedPath:
        ...


@runtime_checkable
class BaselineReader(Protocol):
    def read_baseline(self, workspace: WorkspaceResolution) -> tuple[BaselineEntry, ...]:
        ...


@runtime_checkable
class EvidenceStore(Protocol):
    def append_evidence(self, evidence: ValidationEvidence) -> None:
        ...

    def list_evidence(self, run_id: str, task_id: str) -> tuple[ValidationEvidence, ...]:
        ...


@runtime_checkable
class AuditStore(Protocol):
    def append_event(self, event: AuditEvent) -> None:
        ...

    def list_events(self, run_id: str, task_id: str) -> tuple[AuditEvent, ...]:
        ...
