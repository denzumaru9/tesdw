# DW Capability Expansion Plan

This is an isolated capability lab in tesdw. Production DW is not modified.

| Capability | Script/provider | Proof required |
|---|---|---|
| Reasoning | Qwen local endpoint | Request/response, schema correctness, latency |
| Speech-to-text | faster-whisper | Indonesian/English transcription and WER |
| Text-to-speech | Kokoro | Generated audio, intelligibility and latency |
| Elite coding | OpenHands CLI adapter | Isolated workspace, diff audit, tests |
| Orchestration/recovery | LangGraph + SQLite | Checkpoint/resume/idempotency |
| Persistent memory | Mem0 | Scoped add/search/delete and tenant isolation |
| Temporal knowledge | Graphiti | Episode persistence and temporal retrieval |
| Networking | HTTPS diagnostics | Explicit allowlist, TLS validation |
| Social media | Official API adapter | OAuth scope, consent, rate limits |
| Market analysis | CSV OHLCV analysis | Reproducible read-only statistics |
| Mechanical engineering | SI calculations | Dimensional checks and engineering review |
| Defensive security | Bandit | Static findings on authorized code |
| Other applications | Typed API/MCP adapters | Least privilege and audit |

Market functionality is read-only analysis; no trading or wallet access. Security
functionality is defensive only. Agent execution must use disposable workspaces.
Third-party source, model, tokenizer, dataset, and voice licenses are separate.
