"""不可覆盖地追加一个 Audit Event 的纯动作。"""

from .domain import AuditEvent


def append_audit_event(
    events: tuple[AuditEvent, ...], event: AuditEvent
) -> tuple[AuditEvent, ...]:
    if any(existing.event_id == event.event_id for existing in events):
        raise ValueError(f"Audit Event ID 已存在: {event.event_id}")
    return events + (event,)
