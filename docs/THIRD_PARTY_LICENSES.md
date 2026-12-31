# Third-Party Source and Model License Register

This is a preliminary register for candidate integrations, not a legal opinion.
The license must be checked again at the exact commit/tag and for every transitive
dependency and downloadable artifact before redistribution.

| Project | Candidate use | Upstream license reported | Required handling |
|---|---|---|---|
| OpenHands | Software engineering agent | MIT (core; enterprise subtree has separate terms) | Preserve LICENSE and copyright notices; exclude separately licensed enterprise code |
| LangGraph | Stateful orchestration and checkpoints | MIT | Preserve LICENSE and copyright notices |
| Mem0 | Persistent memory | Apache-2.0 | Include license and applicable NOTICE/attribution; check dependencies |
| Graphiti | Temporal knowledge graph | Apache-2.0 | Verify current upstream package metadata and preserve notices |
| Qwen2.5 0.5B/1.5B | Local reasoning model | Apache-2.0 for these model sizes | Pin model revision; retain model LICENSE; separately inspect tokenizer, dataset, and artifacts |
| faster-whisper | Speech-to-text | MIT | Preserve LICENSE; separately review downloaded Whisper model terms |
| Kokoro | Text-to-speech | Apache-2.0 | Preserve LICENSE; review voice packs and phonemizer dependencies independently |
| MCP Python SDK | Social/application tool connectors | MIT | Preserve LICENSE; authorize each connector and tool scope |
| OpenMDAO | Mechanical engineering analysis | Apache-2.0 | Preserve LICENSE/NOTICE; validate numerical assumptions |
| Bandit | Defensive Python static analysis | Apache-2.0 | Preserve LICENSE/NOTICE; use only for authorized codebases |

## Copying rules

- MIT: retain copyright and license notices in copies/substantial portions.
- Apache-2.0: provide the license, mark modified files, retain applicable notices,
  and include any upstream NOTICE content that applies.
- Never remove upstream attribution or imply upstream endorsement.
- Prefer package/API integration over copying whole repositories.
- Do not vendor a project until its complete license tree and dependencies have
  been checked. A repository without an explicit license is not approved for
  copying.
- Model weights and datasets are separate assets; a permissive source-code license
  is not proof that every model artifact is freely redistributable.

## Primary upstream license references

- OpenHands: https://github.com/All-Hands-AI/OpenHands/blob/main/LICENSE
- LangGraph: https://github.com/langchain-ai/langgraph/blob/main/LICENSE
- Mem0: https://github.com/mem0ai/mem0/blob/main/LICENSE
- Graphiti: https://github.com/getzep/graphiti/blob/main/LICENSE
- Qwen: https://github.com/QwenLM/Qwen
- faster-whisper: https://github.com/SYSTRAN/faster-whisper/blob/master/LICENSE
- Kokoro: https://github.com/hexgrad/kokoro/blob/main/LICENSE
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk/blob/main/LICENSE
- OpenMDAO: https://github.com/OpenMDAO/OpenMDAO/blob/master/LICENSE
- Bandit: https://github.com/PyCQA/bandit/blob/main/LICENSE
