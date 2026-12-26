#!/usr/bin/env python3
"""Test-only safe-bootstrap policy prototype for a disposable DW checkout.

This deliberately does not modify gemini_runner.py or official repositories.
It exercises the existing DW path confinement, task authorization and atomic
patch engine behind an immutable exact-path creation grant.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path, PurePosixPath
from unittest import TestCase, main
from unittest.mock import patch

DW_ROOT = Path(__import__("os").environ.get("DW_RUNTIME_ROOT", Path(__file__).resolve().parents[1] / "dw-runtime")).resolve()
if str(DW_ROOT) not in sys.path:
    sys.path.insert(0, str(DW_ROOT))

from dw_engine.contracts import Task
from dw_engine.execution import ExecutionDenied, execute_task_patches
from dw_engine.patches import FilePatch, NEW_FILE_PRECONDITION
from dw_engine.paths import UnsafePath, confined_path

APPROVED_ROOTS = {"app", "src", "lib"}
APPROVED_EXTENSIONS = {".py", ".kt", ".java", ".xml", ".js", ".ts", ".tsx", ".html", ".css", ".json", ".sql"}
DENIED_PARTS = {
    ".github", ".dw", "auth", "authentication", "authorization", "security",
    "permissions", "identity", "crypto", "secrets", "secret", "credentials",
    "credential", "billing", "payment", "private_keys",
}
DENIED_NAMES = {
    ".env", "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "poetry.lock", "Cargo.lock", "id_rsa", "id_ed25519",
}
DENIED_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}


def authorize_new_file(root: Path, relative: str, immutable_task_scope: frozenset[str]) -> Path:
    """Validate a create target against a precomputed, exact task path grant."""
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise ExecutionDenied("new-file path must be a POSIX relative path")
    candidate = PurePosixPath(relative)
    if candidate.is_absolute() or candidate.as_posix() != relative or any(p in {"", ".", ".."} for p in candidate.parts):
        raise ExecutionDenied("new-file path is not normalized and confined")
    if relative not in immutable_task_scope:
        raise ExecutionDenied("new-file path was not declared in immutable task scope")
    if len(candidate.parts) < 2 or candidate.parts[0] not in APPROVED_ROOTS:
        raise ExecutionDenied("new-file path is outside approved implementation roots")
    if candidate.suffix.lower() not in APPROVED_EXTENSIONS:
        raise ExecutionDenied("new-file extension is not approved")
    parts = {part.lower().replace("-", "_") for part in candidate.parts}
    name = candidate.name.lower()
    if parts & DENIED_PARTS or name in DENIED_NAMES or candidate.suffix.lower() in DENIED_SUFFIXES:
        raise ExecutionDenied("new-file path is security-sensitive or prohibited")
    try:
        target = confined_path(root, relative, must_exist=False)
    except (UnsafePath, OSError, RuntimeError) as exc:
        raise ExecutionDenied(str(exc)) from exc
    if target.exists():
        raise ExecutionDenied("new-file creation cannot overwrite an existing path")
    if not target.parent.is_dir():
        raise ExecutionDenied("new-file parent directory must already exist")
    return target


def create_one(root: Path, relative: str, content: str, task_scope: frozenset[str]) -> None:
    authorize_new_file(root, relative, task_scope)
    task = Task(id="bootstrap-test", title="Create one pre-authorized implementation file",
                allowed_paths=(relative,), risk="normal")
    execute_task_patches(root, task, [
        FilePatch(path=relative, expected_sha256=NEW_FILE_PRECONDITION, content=content)
    ])


class SafeBootstrapAcceptance(TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="dw-bootstrap-")
        self.root = Path(self.temp.name).resolve()
        import subprocess
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / "app" / "src").mkdir(parents=True)
        (self.root / "src").mkdir()
        (self.root / "lib").mkdir()
        self.grant = frozenset({"app/src/main.py"})

    def tearDown(self):
        self.temp.cleanup()

    def denied(self, path, grant=None):
        with self.assertRaises(ExecutionDenied):
            authorize_new_file(self.root, path, self.grant if grant is None else grant)

    def test_allowed_create_uses_real_dw_patch_engine(self):
        create_one(self.root, "app/src/main.py", "print('safe bootstrap')\n", self.grant)
        self.assertEqual((self.root / "app/src/main.py").read_text(), "print('safe bootstrap')\n")

    def test_undeclared_create_denied(self):
        self.denied("app/other.py")

    def test_existing_path_overwrite_denied(self):
        target = self.root / "app/src/main.py"
        target.write_text("original\n")
        self.denied("app/src/main.py")
        self.assertEqual(target.read_text(), "original\n")

    def test_traversal_denied(self):
        self.denied("app/../outside.py", frozenset({"app/../outside.py"}))

    def test_absolute_path_denied(self):
        self.denied(str(self.root / "app" / "x.py"), frozenset({str(self.root / "app" / "x.py")}))

    def test_symlink_component_denied(self):
        outside = Path(self.temp.name).parent / (Path(self.temp.name).name + "-outside")
        outside.mkdir()
        try:
            (self.root / "app" / "linked").symlink_to(outside, target_is_directory=True)
            self.denied("app/linked/escape.py", frozenset({"app/linked/escape.py"}))
        finally:
            outside.rmdir()

    def test_sensitive_path_denied(self):
        self.denied("app/secrets/token.py", frozenset({"app/secrets/token.py"}))
        self.denied("app/.env", frozenset({"app/.env"}))
        self.denied("app/identity/guard.py", frozenset({"app/identity/guard.py"}))

    def test_missing_parent_denied(self):
        self.denied("app/missing/child.py", frozenset({"app/missing/child.py"}))

    def test_unapproved_root_and_extension_denied(self):
        self.denied("docs/notes.md", frozenset({"docs/notes.md"}))
        self.denied("app/manifest.lock", frozenset({"app/manifest.lock"}))

    def test_task_allowlist_is_second_boundary(self):
        relative = "app/src/main.py"
        authorize_new_file(self.root, relative, self.grant)
        task = Task(id="bootstrap-test", title="Create file", allowed_paths=("app/other.py",), risk="normal")
        with self.assertRaises(ExecutionDenied):
            execute_task_patches(self.root, task, [
                FilePatch(path=relative, expected_sha256=NEW_FILE_PRECONDITION, content="x")
            ])

    def test_failed_multi_file_transaction_rolls_back_created_file(self):
        import dw_engine.patches as patch_module
        real_link = patch_module.os.link
        calls = {"count": 0}
        def fail_second_link(source, destination, *args, **kwargs):
            calls["count"] += 1
            if calls["count"] == 2:
                raise OSError("injected link failure")
            return real_link(source, destination, *args, **kwargs)
        task = Task(id="bootstrap-test", title="Create two pre-authorized files",
                    allowed_paths=("app/first.py", "app/second.py"), risk="normal")
        scope = frozenset({"app/first.py", "app/second.py"})
        for path in scope:
            authorize_new_file(self.root, path, scope)
        with patch("dw_engine.patches.os.link", side_effect=fail_second_link):
            with self.assertRaises(Exception):
                execute_task_patches(self.root, task, [
                    FilePatch("app/first.py", NEW_FILE_PRECONDITION, "first\n"),
                    FilePatch("app/second.py", NEW_FILE_PRECONDITION, "second\n"),
                ])
        self.assertFalse((self.root / "app/first.py").exists())
        self.assertFalse((self.root / "app/second.py").exists())


if __name__ == "__main__":
    suite = main(exit=False).result
    if suite.wasSuccessful():
        print("SAFE_BOOTSTRAP_ACCEPTANCE=PASS")
