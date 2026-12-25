# tesdw — Qwen Capability Distillation Lab

This repository is an isolated research laboratory for studying and distilling selected capabilities of Qwen into a smaller experimental student model. It is not the production DW runtime.

## Research objective

Use the official Qwen2.5-1.5B-Instruct model as a teacher to generate carefully validated instruction/response examples, then train and evaluate a separate Qwen2.5-0.5B-Instruct student. The intended result is a smaller experimental model whose measured behavior can be compared with the teacher and with deterministic DW-native tools.

This is capability transfer through data and training, not an exact copy of Qwen's weights, architecture, or complete intelligence. A distilled student remains a separately trained model and must be described accurately.

## Model candidates

- Teacher: `Qwen/Qwen2.5-1.5B-Instruct` (Apache-2.0).
- Student: `Qwen/Qwen2.5-0.5B-Instruct` (Apache-2.0).
- Optional GGUF inference artifacts may be used for local teacher generation, but training should use a compatible Transformers checkpoint rather than assuming a quantized GGUF is directly fine-tunable.

Verify each model card, revision, tokenizer compatibility, and license before downloading or redistributing artifacts.

## Research stages

1. **Audit** — record exact model IDs, immutable revisions, tokenizer identity, license, format, file hashes, and resource requirements.
2. **Dataset design** — define task families and generate teacher responses with provenance. Never treat unverified teacher output as ground truth.
3. **Dataset quality gate** — deduplicate, validate schemas, run deterministic checks, reject unsafe or malformed examples, and preserve train/validation/test separation.
4. **Student training** — begin with response-based supervised fine-tuning (SFT). Log hyperparameters, data hashes, seed, runtime, and checkpoint hashes.
5. **Evaluation** — compare teacher, student, and deterministic baselines on identical held-out tasks. Measure correctness, execution, robustness, and hallucination separately.
6. **DW integration proposal** — only after reproducible acceptance, package the student behind DW's model-independent local inference interface. Do not change production DW from this lab.

## Non-goals and safety boundaries

- No claim of exact intelligence cloning.
- No model weights or Hugging Face tokens committed to Git.
- No automatic uploads to a Hugging Face account.
- No external inference APIs or paid services.
- No production DW changes, deployment, or merge from this laboratory.
- No generated code is executed unless a specific bounded evaluation harness explicitly permits it.
- Never use teacher-generated examples as their own validation evidence.

## Initial commands

Install the pinned research dependencies in an isolated Python environment, then inspect the configs and scripts. Model downloads and generation are explicit opt-in operations.

See `configs/`, `scripts/`, and `docs/RESEARCH_PROTOCOL.md`.

## Current status

Scaffolding only. No model weights have been downloaded, no teacher dataset has been generated, and no student training or capability acceptance has been performed.
