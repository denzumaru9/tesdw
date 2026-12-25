#!/usr/bin/env python3
"""Validate response-distillation JSONL without treating teacher output as truth."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset")
    parser.add_argument("--expected-split", choices=("train", "validation", "test"), required=True)
    args = parser.parse_args()
    path = Path(args.dataset)
    seen: set[str] = set()
    count = 0
    failures: list[str] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            row = json.loads(line)
            if row.get("schema_version") != 1:
                raise ValueError("unsupported schema_version")
            if row.get("split") != args.expected_split:
                raise ValueError("split mismatch")
            if row.get("review_status") != "candidate_unreviewed":
                raise ValueError("unexpected review_status")
            if not row.get("task_id") or not row.get("task_family"):
                raise ValueError("missing task identity")
            messages = row.get("messages")
            if not isinstance(messages, list) or not messages:
                raise ValueError("messages must be a non-empty array")
            if not isinstance(row.get("teacher_answer"), str) or not row["teacher_answer"].strip():
                raise ValueError("teacher_answer is empty")
            fingerprint = hashlib.sha256(
                (json.dumps(messages, sort_keys=True) + row["teacher_answer"]).encode()
            ).hexdigest()
            if fingerprint in seen:
                raise ValueError("duplicate example")
            seen.add(fingerprint)
            count += 1
        except Exception as exc:
            failures.append(f"line {line_number}: {exc}")
    result = {"status": "PASS" if count and not failures else "FAIL",
              "valid_examples": count, "failures": failures,
              "dataset_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
