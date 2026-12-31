"""Auditable catalog of candidate open-source capabilities for DW.

Provider licenses are upstream-reported and must be rechecked at the exact
revision selected for integration. Model-weight terms are separate from source.
"""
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


CAPABILITIES: tuple[Capability, ...] = (
    Capability("reasoning", "Reasoning and language intelligence",
        "Local inference, instruction following, structured reasoning, multilingual support.",
        "candidate", (Provider("Qwen2.5 0.5B/1.5B", "https://github.com/QwenLM",
        "Apache-2.0 (verify exact model card)", "model backend",
        "Pin model revision and tokenizer; weights are separately licensed artifacts."),)),
    Capability("speech", "Speech-to-text and text-to-speech",
        "Offline transcription and local speech synthesis behind independent interfaces.",
        "candidate", (
            Provider("faster-whisper", "https://github.com/SYSTRAN/faster-whisper", "MIT", "STT adapter"),
            Provider("Kokoro", "https://github.com/hexgrad/kokoro", "Apache-2.0", "TTS adapter",
                     "Check voice/model artifact terms and language coverage separately."))),
    Capability("software_engineering", "Software engineering",
        "Repository understanding, code changes, test execution, debugging, and evidence-backed patches.",
        "candidate", (
            Provider("OpenHands", "https://github.com/All-Hands-AI/OpenHands",
                     "MIT (core; enterprise subtree has separate terms)", "isolated executor adapter"),
            Provider("LangGraph", "https://github.com/langchain-ai/langgraph", "MIT",
                     "stateful orchestration adapter")),
        "Run code only in a disposable workspace with explicit filesystem, network, and command policies."),
    Capability("memory", "Persistent and temporal memory",
        "Persistent memory, entity relationships, temporal facts, provenance, and retrieval.",
        "candidate", (
            Provider("Mem0", "https://github.com/mem0ai/mem0", "Apache-2.0", "memory provider adapter"),
            Provider("Graphiti", "https://github.com/getzep/graphiti", "Apache-2.0",
                     "temporal knowledge adapter")),
        "Require tenant isolation, retention controls, provenance, export, and deletion semantics."),
    Capability("networking", "Networking",
        "Connectivity diagnostics, DNS/TLS/HTTP health checks, and API client integrations.",
        "candidate", (),
        "No scanning of third-party networks; operate only on explicitly configured endpoints."),
    Capability("social_media", "Social media",
        "User-authorized publishing, inbox/mention reading, moderation queues, and analytics through official APIs.",
        "candidate", (Provider("MCP Python SDK", "https://github.com/modelcontextprotocol/python-sdk",
        "MIT", "tool connector"),),
        "Respect platform terms, OAuth scopes, rate limits, consent, and anti-spam controls; no scraping or mass messaging."),
    Capability("crypto_market_education", "Market-data education",
        "Not enabled in this experiment.", "excluded", (),
        "No trading, exchange access, order placement, wallet integration, or buy/sell recommendations."),
    Capability("mechanical_engineering", "Mechanical engineering",
        "Unit-aware engineering calculations, model-based analysis, and optimization support.",
        "candidate", (Provider("OpenMDAO", "https://github.com/OpenMDAO/OpenMDAO",
        "Apache-2.0", "engineering analysis adapter"),),
        "Outputs are educational/design aids and require qualified engineering review before real-world use."),
    Capability("defensive_security", "Defensive security engineering",
        "Static analysis, dependency auditing, secure configuration checks, and SBOM/report generation.",
        "candidate", (Provider("Bandit", "https://github.com/PyCQA/bandit",
        "Apache-2.0", "static-analysis adapter"),),
        "Defensive-only scope; no exploitation, credential theft, persistence, evasion, or unauthorized access."),
    Capability("application_integrations", "Other application integrations",
        "Allowlisted tools and data sources exposed through typed, auditable connectors.",
        "candidate", (Provider("MCP Python SDK", "https://github.com/modelcontextprotocol/python-sdk",
        "MIT", "MCP client/server adapter"),),
        "Require explicit user authorization, least-privilege scopes, timeouts, and audit events."),
)


def get_capability(capability_id: str) -> Optional[Capability]:
    """Return one capability by stable identifier, or None."""
    return next((item for item in CAPABILITIES if item.capability_id == capability_id), None)


def validate_catalog() -> list[str]:
    """Return catalog integrity errors; an empty list means structurally valid."""
    errors: list[str] = []
    ids = [item.capability_id for item in CAPABILITIES]
    if len(ids) != len(set(ids)):
        errors.append("duplicate capability_id")
    allowed_statuses = {"candidate", "adapter_ready", "validated", "excluded"}
    for item in CAPABILITIES:
        if item.status not in allowed_statuses:
            errors.append(f"{item.capability_id}: invalid status {item.status!r}")
        if not item.capability_id or not item.name or not item.scope:
            errors.append("capability entries require id, name, and scope")
        if item.status == "excluded" and item.providers:
            errors.append(f"{item.capability_id}: excluded capability must not have providers")
        for provider in item.providers:
            if not provider.repository.startswith("https://github.com/"):
                errors.append(f"{item.capability_id}: provider URL must be a GitHub repository")
            if not provider.license:
                errors.append(f"{item.capability_id}: provider license is required")
    return errors
