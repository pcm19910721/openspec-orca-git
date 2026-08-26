"""Audit Event 与 JSON 之间的单一编解码动作。"""

from __future__ import annotations

import json
from typing import Any

from .decoding import decode_enum, decode_integer, decode_json, decode_object, decode_string, decode_strings
from .domain import AuditEvent, ContractDecodeError, Diagnostic, TaskState


def audit_event_from_dict(value: Any) -> AuditEvent:
    diagnostics: list[Diagnostic] = []
    fields = {"schemaVersion", "eventId", "occurredAt", "actor", "runId", "taskId", "contractRevision", "fromState", "toState", "reason", "evidenceRefs"}
    data = decode_object(value, "$", required=fields, allowed=fields, diagnostics=diagnostics)
    event = AuditEvent(
        schema_version=decode_integer(data.get("schemaVersion"), "$.schemaVersion", diagnostics),
        event_id=decode_string(data.get("eventId"), "$.eventId", diagnostics),
        occurred_at=decode_string(data.get("occurredAt"), "$.occurredAt", diagnostics),
        actor=decode_string(data.get("actor"), "$.actor", diagnostics),
        run_id=decode_string(data.get("runId"), "$.runId", diagnostics),
        task_id=decode_string(data.get("taskId"), "$.taskId", diagnostics),
        contract_revision=decode_integer(data.get("contractRevision"), "$.contractRevision", diagnostics),
        from_state=decode_enum(TaskState, data.get("fromState"), "$.fromState", diagnostics),
        to_state=decode_enum(TaskState, data.get("toState"), "$.toState", diagnostics),
        reason=decode_string(data.get("reason"), "$.reason", diagnostics),
        evidence_refs=decode_strings(data.get("evidenceRefs"), "$.evidenceRefs", diagnostics),
    )
    if diagnostics:
        raise ContractDecodeError(tuple(diagnostics))
    return event


def audit_event_from_json(text: str) -> AuditEvent:
    return audit_event_from_dict(decode_json(text))


def audit_event_to_json(event: AuditEvent) -> str:
    return json.dumps(event.to_dict(), ensure_ascii=False, indent=2) + "\n"
