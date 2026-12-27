#!/usr/bin/env python3
"""Acceptance tests for the integrated disposable gemini_runner bootstrap path."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd().resolve()
sys.path.insert(0, str(ROOT))
import gemini_runner as runner
from dw_engine.contracts import Task
from dw_engine.execution import ExecutionDenied, execute_task_patches
from dw_engine.patches import FilePatch, NEW_FILE_PRECONDITION

GRANT = "app/src/new_service.py"
os.environ["DW_BOOTSTRAP_ALLOWED_PATHS"] = json.dumps([GRANT])


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def init_fixture():
    temp = tempfile.TemporaryDirectory(prefix="dw-runner-bootstrap-")
    root = Path(temp.name).resolve()
    (root / "app/src").mkdir(parents=True)
    (root / "app/src/existing.py").write_text("def existing():\n    return 1\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "dw-test@example.invalid"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "DW Acceptance"], cwd=root, check=True)
    subprocess.run(["git", "add", "app/src/existing.py"], cwd=root, check=True)
    subprocess.run(["git", "commit", "-qm", "fixture"], cwd=root, check=True)
    runner.ROOT = root
    return temp, root, ["app/src/existing.py"]


def candidate(path, content):
    return {
        "summary": "Adds the pre-authorized service implementation entry point.",
        "changes": [{"path": path, "content": content}],
    }


def test_integrated_create():
    temp, root, tracked = init_fixture()
    try:
        body = "def create_service(name):\n    return {'name': name}\n"
        grants, error = runner.parse_bootstrap_allowed_paths(os.environ["DW_BOOTSTRAP_ALLOWED_PATHS"], root)
        check(error is None and grants == frozenset({GRANT}), f"exact grant parsing failed: {error}")
        changes, error = runner.inspect_candidate(
            candidate(GRANT, body), tracked, root=root,
            task="Implement the assigned service entry point",
            allowed_targets={GRANT},
            allowed_new_paths=grants,
        )
        check(error is None, f"integrated candidate rejected: {error}")
        check(changes == [{"path": GRANT, "content": body}], "normalized create differs")
        check(runner.has_real_changes(changes, tracked, root=root, allowed_new_paths=grants), "new implementation not counted as a real change")
        task = Task(id="bootstrap-integration", title="Create pre-authorized service implementation",
                    allowed_paths=(GRANT,), risk="normal")
        patches = runner.build_file_patches(changes, tracked, root=root, authorized_new_paths=grants)
        check(len(patches) == 1 and patches[0].expected_sha256 == NEW_FILE_PRECONDITION,
              "runner final patch builder did not use the create-only precondition")
        execute_task_patches(root, task, patches)
        check((root / GRANT).read_text(encoding="utf-8") == body, "DW patch engine did not create the new source")
        print("INTEGRATED_CANDIDATE_TO_PATCH=PASS")
    finally:
        temp.cleanup()


def test_undeclared_path_rejected():
    temp, root, tracked = init_fixture()
    try:
        changes, error = runner.inspect_candidate(
            candidate("app/src/other.py", "def other():\n    return 2\n"),
            tracked, root=root, task="Implement another service",
            allowed_targets={"app/src/other.py"},
            allowed_new_paths=(GRANT,),
        )
        check(changes is None and error, "undeclared path unexpectedly accepted")
        print("UNDECLARED_CREATE_DENIED=PASS")
    finally:
        temp.cleanup()


def test_existing_path_still_uses_tracked_edit_rules():
    temp, root, tracked = init_fixture()
    try:
        body = "def existing():\n    return 2\n"
        changes, error = runner.inspect_candidate(
            candidate("app/src/existing.py", body), tracked, root=root,
            task="Update the existing service",
            allowed_targets={"app/src/existing.py"},
        )
        check(error is None and changes, f"existing tracked edit regressed: {error}")
        print("EXISTING_TRACKED_EDIT_PRESERVED=PASS")
    finally:
        temp.cleanup()


def test_missing_parent_and_sensitive_grants_rejected():
    temp, root, tracked = init_fixture()
    try:
        missing = "app/missing/new.py"
        check(not runner.allowed_new(missing, root=root, authorized_new_paths=(missing,)), "missing parent accepted")
        (root / "app/secrets").mkdir(parents=True)
        sensitive = "app/secrets/new.py"
        check(not runner.allowed_new(sensitive, root=root, authorized_new_paths=(sensitive,)), "sensitive path accepted")
        os.environ["DW_BOOTSTRAP_ALLOWED_PATHS"] = json.dumps([GRANT])
        print("MISSING_PARENT_AND_SENSITIVE_PATH_DENIED=PASS")
    finally:
        temp.cleanup()


def test_patch_engine_rejects_overwrite_precondition():
    temp, root, tracked = init_fixture()
    try:
        target = root / GRANT
        target.write_text("original\n", encoding="utf-8")
        task = Task(id="bootstrap-integration", title="Create file", allowed_paths=(GRANT,), risk="normal")
        try:
            execute_task_patches(root, task, [FilePatch(GRANT, NEW_FILE_PRECONDITION, "replacement\n")])
        except Exception:
            pass
        else:
            raise AssertionError("new-file precondition overwrote an existing file")
        check(target.read_text(encoding="utf-8") == "original\n", "existing file was changed")
        print("NO_OVERWRITE_PRECONDITION=PASS")
    finally:
        temp.cleanup()


if __name__ == "__main__":
    test_integrated_create()
    test_undeclared_path_rejected()
    test_existing_path_still_uses_tracked_edit_rules()
    test_missing_parent_and_sensitive_grants_rejected()
    test_patch_engine_rejects_overwrite_precondition()
    print("DW_RUNNER_SAFE_BOOTSTRAP_INTEGRATION=PASS")
