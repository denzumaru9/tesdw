#!/usr/bin/env python3
"""Train a small student on reviewed teacher responses (sequence-level SFT)."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from datasets import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)


def load_rows(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not rows:
        raise ValueError(f"No examples in {path}")
    if any(row.get("review_status") != "approved" for row in rows):
        raise ValueError("Training accepts only examples explicitly marked review_status=approved")
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", required=True)
    parser.add_argument("--validation", required=True)
    parser.add_argument("--student", default="Qwen/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--revision", required=True, help="Immutable student checkpoint SHA")
    parser.add_argument("--output", default="artifacts/student-sft")
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if len(args.revision) < 7:
        parser.error("--revision must be an immutable commit SHA")
    if args.max_length < 128 or args.max_length > 4096:
        parser.error("--max-length must be between 128 and 4096")

    train_rows = load_rows(Path(args.train))
    validation_rows = load_rows(Path(args.validation))
    token = os.environ.get("HF_TOKEN")
    tokenizer = AutoTokenizer.from_pretrained(args.student, revision=args.revision, token=token)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.student, revision=args.revision, token=token, torch_dtype="auto"
    )

    def encode(row: dict) -> dict:
        messages = list(row["messages"]) + [
            {"role": "assistant", "content": row["teacher_answer"]}
        ]
        text = tokenizer.apply_chat_template(messages, tokenize=False)
        encoded = tokenizer(text, truncation=True, max_length=args.max_length)
        encoded["labels"] = list(encoded["input_ids"])
        return encoded

    train_ds = Dataset.from_list([encode(row) for row in train_rows])
    validation_ds = Dataset.from_list([encode(row) for row in validation_rows])

    def collate(features):
        batch = tokenizer.pad(features, padding=True, return_tensors="pt")
        labels = batch["labels"].clone()
        labels[batch["attention_mask"] == 0] = -100
        batch["labels"] = labels
        return batch

    training_args = TrainingArguments(
        output_dir=args.output,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=args.gradient_accumulation,
        learning_rate=args.learning_rate,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_steps=5,
        report_to=[],
        seed=args.seed,
        fp16=False,
        bf16=False,
        gradient_checkpointing=True,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=validation_ds,
        data_collator=collate,
    )
    trainer.train()
    trainer.save_model(args.output)
    tokenizer.save_pretrained(args.output)
    print(json.dumps({
        "status": "TRAINING_COMPLETED",
        "student": args.student,
        "revision": args.revision,
        "output": args.output,
        "train_examples": len(train_rows),
        "validation_examples": len(validation_rows),
        "method": "sequence_level_supervised_fine_tuning",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
