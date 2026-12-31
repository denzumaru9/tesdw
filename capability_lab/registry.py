"""Minimal, permission-aware adapter registry owned by DW.

Adapters are deliberately injected by the host application. Importing this
module never imports or executes a third-party agent, model, or tool.
"""

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol


@dataclass(frozen=True)
class CapabilityResult:
    capability_id: str
    status: str
    output: Mapping[str, Any] = field(default_factory=dict)
    evidence: tuple[str, ...] = ()


class CapabilityAdapter(Protocol):
    """Contract implemented by a provider-specific adapter."""

    capability_id: str

    async def healthcheck(self) -> bool:
        """Return whether the configured provider is available."""

    async def execute(self, payload: Mapping[str, Any]) -> CapabilityResult:
        """Execute one bounded request and return structured evidence."""


class AdapterRegistry:
    """Explicit registry; duplicate registrations fail closed."""

    def __init__(self) -> None:
        self._adapters: dict[str, CapabilityAdapter] = {}

    def register(self, adapter: CapabilityAdapter) -> None:
        capability_id = getattr(adapter, "capability_id", "")
        if not isinstance(capability_id, str) or not capability_id.strip():
            raise ValueError("adapter must declare a non-empty capability_id")
        if capability_id in self._adapters:
            raise ValueError(f"adapter already registered: {capability_id}")
        self._adapters[capability_id] = adapter

    def get(self, capability_id: str) -> CapabilityAdapter:
        try:
            return self._adapters[capability_id]
        except KeyError as exc:
            raise LookupError(f"no adapter registered for {capability_id}") from exc

    def registered_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._adapters))
