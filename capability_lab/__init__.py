"""DW capability expansion research scaffold.

This package contains only DW-owned integration contracts and metadata.
It does not vendor third-party implementation code.
"""

from .catalog import CAPABILITIES, get_capability, validate_catalog
from .registry import AdapterRegistry, CapabilityAdapter, CapabilityResult

__all__ = [
    "CAPABILITIES",
    "AdapterRegistry",
    "CapabilityAdapter",
    "CapabilityResult",
    "get_capability",
    "validate_catalog",
]
