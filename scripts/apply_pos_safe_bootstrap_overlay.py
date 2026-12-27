#!/usr/bin/env python3
"""Add a test-only patch-builder seam to the disposable DW runner copy.

The production DW main branch already owns exact-path authorization, validation,
and create-only preconditions. This overlay adds only a callable helper so the
integration test can exercise the same policy end-to-end without duplicating it.
"""
from pathlib import Path

runner = Path("pos-target/gemini_runner.py")
source = runner.read_text(encoding="utf-8")
if "def build_file_patches(" in source:
    print("DW_PATCH_BUILDER_ALREADY_PRESENT")
    raise SystemExit(0)

marker = "def main():\n"
if source.count(marker) != 1:
    raise SystemExit("Refusing ambiguous DW runner patch-builder insertion")

helper = '''def build_file_patches(changes, tracked, root=ROOT, authorized_new_paths=()):
    """Build final preconditioned patches using DW's existing path policy."""
    patches = []
    for item in changes:
        name = item.get("path")
        content = item.get("content")
        if not isinstance(name, str) or not isinstance(content, str):
            raise ValueError("malformed path/content pair")
        if name not in tracked:
            if not allowed_new(name, root=root, authorized_new_paths=authorized_new_paths):
                raise ValueError("new path lacks exact pre-generation authorization: " + name)
            expected = NEW_FILE_PRECONDITION
        else:
            if not allowed(name, root=root):
                raise ValueError("tracked path is outside DW's existing-file policy: " + name)
            expected = sha256_text((root / name).read_text(encoding="utf-8"))
        patches.append(FilePatch(path=name, expected_sha256=expected, content=content))
    return patches


'''
source = source.replace(marker, helper + marker, 1)
runner.write_text(source, encoding="utf-8")
print("DW_TEST_ONLY_PATCH_BUILDER_SEAM=APPLIED")
