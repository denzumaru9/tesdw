#!/usr/bin/env python3
"""Generate candidate response-distillation examples from a pinned local teacher."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="configs/task_seeds.json")
    parser.add_argument("--output", default="data/candidates/train.jsonl")
    parser.add_argument("--teacher", default="Qwen/Qwen2.5-1.5B-Instruct")
    parser.add_argument("--revision", required=True, help="Immutable Hugging Face commit SHA")
    parser.add_argument("--split", choices=("train", "validation", "test"), default="train")
    parser.add_argument("--max-new-tokens", type=int, default=384)
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--trust-remote-code", action="store_true", help="Must be explicitly reviewed before use")
    args = parser.parse_args()

    if len(args.revision) < 7:
        parser.error("--revision must be an immutable commit SHA, not main/latest")
    if args.max_new_tokens < 32 or args.max_new_tokens > 1024:
        parser.error("--max-new-tokens must be between 32 and 1024")
    if not 0 <= args.temperature <= 1.5:
        parser.error("--temperature must be between 0 and 1.5")

    task_path = Path(args.tasks)
    task_blob = task_path.read_bytes()
    task_doc = json.loads(task_blob)
    tasks = task_doc.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise SystemExit("Task seed file must contain a non-empty tasks array")

    # No API key is needed for public models. HF_TOKEN, if present in the
    # environment, is consumed by the library but is never printed or persisted.
    token = os.environ.get("HF_TOKEN")
    tokenizer = AutoTokenizer.from_pretrained(
        args.teacher, revision=args.revision, token=token,
        trust_remote_code=args.trust_remote_code,
    )
    model = AutoModelForCausalLM.from_pretrained(
        args.teacher, revision=args.revision, token=token,
        torch_dtype="auto", device_map="auto",
        trust_remote_code=args.trust_remote_code,
    )
    model.eval()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding="utf-8") as handle:
        for task in tasks:
            if not isinstance(task, dict) or not {"id", "family", "prompt"} <= task.keys():
                raise SystemExit("Invalid task seed entry")
            messages = [
                {"role": "system", "content": "You are generating a candidate training example. Be accurate, state uncertainty, and do not invent evidence."},
                {"role": "user", "content": task["prompt"]},
            ]
            rendered = tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            inputs = tokenizer(rendered, return_tensors="pt").to(model.device)
            with torch.inference_mode():
                generated = model.generate(
                    **inputs,
                    max_new_tokens=args.max_new_tokens,
                    do_sample=args.temperature > 0,
                    temperature=max(args.temperature, 1e-5),
                    pad_token_id=tokenizer.eos_token_id,
                )
            answer_tokens = generated[0, inputs["input_ids"].shape[1]:]
            answer = tokenizer.decode(answer_tokens, skip_special_tokens=True).strip()
            if not answer:
                continue
            record = {
                "schema_version": 1,
                "split": args.split,
                "task_id": task["id"],
                "task_family": task["family"],
                "messages": messages,
                "teacher_answer": answer,
                "provenance": {
                    "teacher_model": args.teacher,
                    "teacher_revision": args.revision,
                    "task_seed_sha256": hashlib.sha256(task_blob).hexdigest(),
                    "generation": {
                        "max_new_tokens": args.max_new_tokens,
                        "temperature": args.temperature,
                    },
                },
                "review_status": "candidate_unreviewed",
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({
        "status": "CANDIDATES_GENERATED",
        "output": str(output),
        "sha256": sha256_file(output),
        "split": args.split,
        "review_required": True,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
