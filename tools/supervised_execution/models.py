"""兼容外观；新代码应从细粒度领域或编解码模块导入。"""

from .audit_codec import audit_event_from_dict, audit_event_from_json, audit_event_to_json
from .contract_codec import task_contract_from_dict, task_contract_from_json, task_contract_to_json
# 显式重导出，避免兼容层成为新实现的反向依赖。
from .domain import (  # noqa: E402
    AUDIT_EVENT_SCHEMA_VERSION,
    TASK_CONTRACT_SCHEMA_VERSION,
    AcceptanceScenario,
    AuditEvent,
    Budget,
    CompletionEvidence,
    ContractDecodeError,
    Diagnostic,
    Operation,
    TaskContract,
    TaskState,
    ValidationKind,
    ValidationPlan,
    ValidationSource,
    ValidationType,
)

__all__ = [
    "AUDIT_EVENT_SCHEMA_VERSION",
    "TASK_CONTRACT_SCHEMA_VERSION",
    "AcceptanceScenario",
    "AuditEvent",
    "Budget",
    "CompletionEvidence",
    "ContractDecodeError",
    "Diagnostic",
    "Operation",
    "TaskContract",
    "TaskState",
    "ValidationKind",
    "ValidationPlan",
    "ValidationSource",
    "ValidationType",
    "audit_event_from_dict",
    "audit_event_from_json",
    "audit_event_to_json",
    "task_contract_from_dict",
    "task_contract_from_json",
    "task_contract_to_json",
]
