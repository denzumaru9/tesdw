# Third-Party License Register

Preliminary upstream license register; recheck the exact tag/commit, full license
tree, dependencies, model files, datasets, and voice packs before redistribution.

| Project | Reported license | Handling |
|---|---|---|
| OpenHands | MIT core; verify subtrees | Retain copyright/license notices |
| LangGraph | MIT | Retain license notices |
| Mem0 | Apache-2.0 | Include license and applicable NOTICE |
| Graphiti | Apache-2.0 | Include license and applicable NOTICE |
| Qwen2.5 0.5B/1.5B | Apache-2.0 per model card | Pin model revision; review tokenizer/artifacts |
| faster-whisper | MIT | Retain notices; review model artifacts |
| Kokoro | Apache-2.0 | Review voice assets and dependencies |
| MCP Python SDK | MIT | Retain notices |
| OpenMDAO | Apache-2.0 | Retain LICENSE/NOTICE |
| Bandit | Apache-2.0 | Retain LICENSE/NOTICE |

No upstream implementation code is copied into this patch. Scripts integrate through
provider packages or documented local APIs. MIT requires preserving notices.
Apache-2.0 requires providing the license, marking modified files, retaining
applicable notices, and complying with its patent/NOTICE provisions.
