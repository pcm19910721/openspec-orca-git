"""受监督执行的只读外部适配器。"""

from .filesystem import FilesystemPathResolver
from .manifest import (
    ManifestError,
    ManifestSnapshot,
    ManifestValidationEntry,
    ManifestWorkspace,
    load_manifest,
)

__all__ = [
    "FilesystemPathResolver",
    "ManifestError",
    "ManifestSnapshot",
    "ManifestValidationEntry",
    "ManifestWorkspace",
    "load_manifest",
]
