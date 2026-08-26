"""验证失败诊断的稳定指纹生成动作。"""

import hashlib
import re

from .stop_types import FailureFingerprint


def build_failure_fingerprint(
    source_id: str, exit_status: int, diagnostic_summary: str
) -> FailureFingerprint:
    normalized = re.sub(r"\s+", " ", diagnostic_summary).strip().casefold()
    value = f"{source_id}\0{exit_status}\0{normalized}"
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return FailureFingerprint(source_id, exit_status, normalized, digest)
