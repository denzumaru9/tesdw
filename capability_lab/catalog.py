"""Auditable candidate catalog; verify exact upstream revisions before redistribution."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Provider:
    name: str
    repository: str
    license: str
    integration_mode: str
    notes: str = ""


@dataclass(frozen=True)
class Capability:
    capability_id: str
    name: str
    scope: str
    status: str
    providers: tuple[Provider, ...] = ()
    safety_boundary: str = ""


CAPABILITIES = (
    Capability("reasoning", "Reasoning", "Local Qwen inference", "candidate",
        (Provider("Qwen2.5 0.5B/1.5B", "https://github.com/QwenLM", "Apache-2.0; verify exact model card", "local model"),)),
    Capability("speech", "Speech", "Offline STT and TTS", "candidate", (
        Provider("faster-whisper", "https://github.com/SYSTRAN/faster-whisper", "MIT", "STT"),
        Provider("Kokoro", "https://github.com/hexgrad/kokoro", "Apache-2.0", "TTS"))),
    Capability("software_engineering", "Software engineering", "Isolated code tasks and stateful workflows", "candidate", (
        Provider("OpenHands", "https://github.com/All-Hands-AI/OpenHands", "MIT core; verify subtrees", "isolated executor"),
        Provider("LangGraph", "https://github.com/langchain-ai/langgraph", "MIT", "workflow"))),
    Capability("memory", "Persistent and temporal memory", "Mem0 and Graphiti providers", "candidate", (
        Provider("Mem0", "https://github.com/mem0ai/mem0", "Apache-2.0", "memory"),
        Provider("Graphiti", "https://github.com/getzep/graphiti", "Apache-2.0", "knowledge graph"))),
    Capability("networking", "Networking", "Allowlisted DNS/TLS/HTTP diagnostics", "candidate", (),
        "Only explicitly configured endpoints; no third-party scanning."),
    Capability("social_media", "Social media", "Official authorized APIs", "candidate", (
        Provider("MCP Python SDK", "https://github.com/modelcontextprotocol/python-sdk", "MIT", "connector"),),
        "Require consent, minimum OAuth scopes, rate limits, and confirmation for publishing."),
    Capability("crypto_market_education", "Market-data education", "Read-only historical market analysis", "candidate", (),
        "No exchange login, wallet, trading automation, order placement, or investment recommendations."),
    Capability("mechanical_engineering", "Mechanical engineering", "Unit-aware deterministic calculations", "candidate", (
        Provider("OpenMDAO", "https://github.com/OpenMDAO/OpenMDAO", "Apache-2.0", "analysis"),),
        "Educational calculations only; real designs require qualified review."),
    Capability("defensive_security", "Defensive security", "Static analysis and dependency hygiene", "candidate", (
        Provider("Bandit", "https://github.com/PyCQA/bandit", "Apache-2.0", "static analysis"),),
        "Defensive-only; no exploit execution or unauthorized access."),
    Capability("application_integrations", "Application integrations", "Typed, allowlisted connectors", "candidate", (
        Provider("MCP Python SDK", "https://github.com/modelcontextprotocol/python-sdk", "MIT", "MCP"),),
        "Least privilege, explicit authorization, timeouts, and audit logs."),
)


def get_capability(capability_id: str) -> Optional[Capability]:
    return next((item for item in CAPABILITIES if item.capability_id == capability_id), None)


def validate_catalog() -> list[str]:
    errors = []
    ids = [item.capability_id for item in CAPABILITIES]
    if len(ids) != len(set(ids)):
        errors.append("duplicate capability_id")
    for item in CAPABILITIES:
        if item.status not in {"candidate", "adapter_ready", "validated", "excluded"}:
            errors.append(f"{item.capability_id}: invalid status")
        for provider in item.providers:
            if not provider.repository.startswith("https://github.com/") or not provider.license:
                errors.append(f"{item.capability_id}: invalid provider metadata")
    return errors
