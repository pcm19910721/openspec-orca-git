"""兼容外观；新代码应按单合同、修订或依赖动作直接导入。"""

from .contract_validation import validate_contract
from .dependency_validation import find_dependency_cycle, validate_contract_set
from .revision_validation import validate_revision

__all__ = [
    "find_dependency_cycle",
    "validate_contract",
    "validate_contract_set",
    "validate_revision",
]
