"""Dependency-injected adapter registry; importing it performs no external actions."""
from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol


@dataclass(frozen=True)
class CapabilityResult:
    capability_id: str
    status: str
    output: Mapping[str, Any] = field(default_factory=dict)
    evidence: tuple[str, ...] = ()


class CapabilityAdapter(Protocol):
    capability_id: str
    async def healthcheck(self) -> bool: ...
    async def execute(self, payload: Mapping[str, Any]) -> CapabilityResult: ...


class AdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, CapabilityAdapter] = {}

    def register(self, adapter: CapabilityAdapter) -> None:
        key = getattr(adapter, "capability_id", "")
        if not isinstance(key, str) or not key.strip():
            raise ValueError("adapter must declare capability_id")
        if key in self._adapters:
            raise ValueError(f"adapter already registered: {key}")
        self._adapters[key] = adapter

    def get(self, capability_id: str) -> CapabilityAdapter:
        if capability_id not in self._adapters:
            raise LookupError(f"no adapter registered for {capability_id}")
        return self._adapters[capability_id]

    def registered_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._adapters))
