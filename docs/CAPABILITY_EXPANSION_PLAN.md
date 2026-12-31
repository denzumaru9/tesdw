# DW Capability Expansion — Integration Plan

## Purpose

This repository is an isolated capability research lab. The patch adds a DW-owned
capability catalog and provider adapter contract. It does not modify the production
DW repository and does not vendor third-party source code.

## Target capability map

| Capability | Open-source candidate | Integration boundary | Acceptance evidence |
|---|---|---|---|
| Reasoning | Qwen2.5 0.5B/1.5B | Existing model-independent local inference API | Prompt suite, JSON/schema checks, latency and memory report |
| Speech-to-text | faster-whisper | Audio input adapter | Indonesian/English transcription corpus, WER report |
| Text-to-speech | Kokoro | Audio output adapter | Audio artifact, intelligibility and latency checks |
| Elite coding | OpenHands | Disposable workspace executor | Patch applies, tests pass, diff scope and command audit |
| Orchestration/recovery | LangGraph | Lifecycle/state adapter | Checkpoint, resume, retry and idempotency tests |
| Persistent memory | Mem0 | Memory provider adapter | Write/read/update/delete, tenant isolation and retention tests |
| Temporal knowledge | Graphiti | Knowledge graph adapter | Entity/relationship/time retrieval and provenance tests |
| Networking | DW-owned diagnostics + allowlisted clients | DNS/TLS/HTTP diagnostics | Only configured targets; timeout and certificate checks |
| Social media | Official APIs via MCP | Per-platform scoped connector | OAuth scope, consent, rate-limit and audit tests |
| Mechanical engineering | OpenMDAO | Analysis adapter | Unit tests, dimensional checks and independent engineering verification |
| Defensive security | Bandit | Static-analysis pipeline | Synthetic vulnerable fixtures detected; no exploit execution |
| Other applications | MCP Python SDK | Allowlisted tool adapter | Schema validation, least privilege, audit and timeout tests |

## Safety and scope

- The market/trading request is excluded: no exchange connectivity, order placement,
  wallet access, trading automation, or buy/sell recommendations.
- Security capability is defensive only: static analysis, dependency hygiene,
  secure configuration, and reporting. No unauthorized access or exploit tooling.
- Social integrations must use official APIs, explicit account authorization,
  minimum OAuth scopes, rate limits, and human confirmation for publishing.
- Mechanical outputs are not certified designs. Real-world use requires qualified
  engineering review and applicable standards.
- Agent code execution must occur in a disposable workspace with no production
  credentials, restricted network access, resource limits, and auditable commands.

## Integration sequence

1. **Foundation (this patch):** capability catalog, provider/license metadata,
   adapter contract, deterministic unit tests.
2. **Runtime adapters:** add one provider at a time behind the contract. Keep every
   dependency optional and pin versions/revisions.
3. **Local proof:** request -> adapter -> provider -> structured response, with
   health, timeout, error, and evidence handling.
4. **Recovery and memory:** checkpoint, replay, idempotency, tenant isolation,
   retention, and deletion tests.
5. **Acceptance:** run the complete isolated test suite and publish an evidence
   bundle. Only accepted components may be proposed for DW integration.

## Important distinction

A repository license does not automatically license model weights, datasets,
voice packs, generated outputs, or transitive dependencies. Recheck the exact
upstream revision and all artifact terms before copying or redistributing code or
weights. This patch intentionally uses clean-room adapter contracts rather than
copying upstream implementation files.
