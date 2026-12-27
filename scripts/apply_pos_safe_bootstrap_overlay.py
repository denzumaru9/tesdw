#!/usr/bin/env python3
"""Apply exact-path safe-bootstrap support to a disposable copied DW runner only."""
from pathlib import Path

runner = Path("pos-target/gemini_runner.py")
source = runner.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Refusing ambiguous safe-bootstrap overlay at {label}: expected 1 match, found {count}")
    source = source.replace(old, new, 1)

# Current DW main already imports NEW_FILE_PRECONDITION; older snapshots did not.
current_import = "from dw_engine.patches import FilePatch, NEW_FILE_PRECONDITION, sha256_text"
legacy_import = "from dw_engine.patches import FilePatch, sha256_text"
if source.count(current_import) == 1:
    pass
elif source.count(legacy_import) == 1:
    replace_once(
        legacy_import,
        current_import,
        "patch-engine import",
    )
else:
    raise SystemExit("Refusing ambiguous safe-bootstrap overlay at patch-engine import")

replace_once(
'''def _safe_existing_source(root, name):
    try:
        confined_path(root, name, must_exist=True)
        return True
    except (UnsafePath, OSError, RuntimeError):
        return False
''',
'''def _bootstrap_grants():
    """Read exact immutable paths supplied by the workflow, never by model output."""
    raw = os.getenv("DW_BOOTSTRAP_ALLOWED_PATHS", "")
    return frozenset(item.strip() for item in raw.split(",") if item.strip())


def _safe_bootstrap_source(root, name):
    """Allow only an exact pre-generation path grant for a genuinely new source file."""
    grants = _bootstrap_grants()
    if len(grants) != 1 or name not in grants:
        return False
    p = PurePosixPath(name)
    implementation_roots = {"app", "src", "lib"}
    implementation_extensions = {
        ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".kt", ".java",
        ".cpp", ".cc", ".cxx", ".h", ".hpp", ".hh", ".hxx", ".sql",
        ".html", ".htm", ".css", ".scss", ".xml",
    }
    denied_parts = {
        ".github", ".dw", "auth", "authentication", "authorization", "security",
        "permission", "permissions", "access_control", "identity", "session",
        "crypto", "cryptography", "rbac", "acl", "policy", "secret", "secrets",
        "credential", "credentials", "private_keys", "billing", "payment",
    }
    denied_names = {
        ".env", "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
        "poetry.lock", "cargo.lock", "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa",
    }
    if (p.is_absolute() or p.as_posix() != name or len(p.parts) < 2
            or p.parts[0] not in implementation_roots
            or p.suffix.lower() not in implementation_extensions
            or any(part.lower().replace("-", "_") in denied_parts for part in p.parts)
            or p.name.lower() in denied_names
            or p.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}):
        return False
    try:
        target = confined_path(root, name, must_exist=False)
        return not target.exists() and target.parent.is_dir()
    except (UnsafePath, OSError, RuntimeError):
        return False


def _safe_existing_source(root, name):
    try:
        confined_path(root, name, must_exist=True)
        return True
    except (UnsafePath, OSError, RuntimeError):
        return False


def _safe_candidate_source(root, name):
    return _safe_existing_source(root, name) or _safe_bootstrap_source(root, name)
''',
    "safe candidate path policy",
)

replace_once(
    "            _safe_existing_source(root, name))",
    "            _safe_candidate_source(root, name))",
    "allowed() candidate path hook",
)

replace_once(
'''    primary_targets = hinted_targets[:4] if hinted_targets else ranked_targets[:4]
    target_constraint = ", ".join(primary_targets) if primary_targets else ", ".join(sorted(relevant_targets))
''',
'''    primary_targets = hinted_targets[:4] if hinted_targets else ranked_targets[:4]
    bootstrap_targets = sorted(
        name for name in _bootstrap_grants()
        if _safe_bootstrap_source(ROOT, name)
    )
    if bootstrap_targets:
        primary_targets = list(dict.fromkeys(primary_targets + bootstrap_targets))
        relevant_targets.update(bootstrap_targets)
    target_constraint = ", ".join(primary_targets) if primary_targets else ", ".join(sorted(relevant_targets))
''',
    "immutable target-scope expansion",
)

replace_once(
'''        try:
            previous = (root / name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return "cannot read existing source to measure patch locality: " + name
''',
'''        try:
            previous = (root / name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            if _safe_bootstrap_source(root, name):
                continue
            return "cannot read existing source to measure patch locality: " + name
''',
    "new-file locality handling",
)

replace_once(
'''        if not isinstance(name, str) or not allowed(name, root=root) or name not in tracked:
            return False
        if not isinstance(content, str):
            return False
        path = root / name
        resolved = path.resolve()
        root_resolved = root.resolve()
        if (root_resolved not in resolved.parents or not resolved.is_file()
                or path.is_symlink()):
            return False
        try:
            current = resolved.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            return False
        if current != content:
            parts = name.lower().split("/")
            is_test = any("test" in part or "spec" in part for part in parts) or path.name.lower().endswith((".test.ts", ".spec.ts", "_test.py", "test.java", "test.kt"))
            if not is_test:
                implementation_change = True
''',
'''        if not isinstance(name, str) or not allowed(name, root=root):
            return False
        if not isinstance(content, str):
            return False
        path = root / name
        is_new = name not in tracked
        if is_new:
            if not _safe_bootstrap_source(root, name):
                return False
            implementation_change = True
            continue
        resolved = path.resolve()
        root_resolved = root.resolve()
        if (root_resolved not in resolved.parents or not resolved.is_file()
                or path.is_symlink()):
            return False
        try:
            current = resolved.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            return False
        if current != content:
            parts = name.lower().split("/")
            is_test = any("test" in part or "spec" in part for part in parts) or path.name.lower().endswith((".test.ts", ".spec.ts", "_test.py", "test.java", "test.kt"))
            if not is_test:
                implementation_change = True
''',
    "new-file real-change validation",
)

replace_once(
'''        if name not in tracked or name in seen: stop("File tidak terlacak atau duplikat: " + name)
        target = (ROOT / name).resolve()
        if ROOT not in target.parents or (ROOT / name).is_symlink() or not target.is_file():
            stop("Target bukan file reguler dalam repository: " + name)
''',
'''        is_bootstrap = name not in tracked and _safe_bootstrap_source(ROOT, name)
        if (name not in tracked and not is_bootstrap) or name in seen:
            stop("File tidak terlacak atau duplikat di luar bootstrap grant: " + name)
        target = (ROOT / name).resolve()
        if ROOT not in target.parents or (ROOT / name).is_symlink():
            stop("Target bukan path reguler dalam repository: " + name)
        if is_bootstrap:
            if target.exists() or not target.parent.is_dir():
                stop("Bootstrap target sudah ada atau parent directory tidak tersedia: " + name)
        elif not target.is_file():
            stop("Target bukan file reguler dalam repository: " + name)
''',
    "final candidate path gate",
)

replace_once(
'''            expected_sha256=sha256_text((ROOT / item["path"]).read_text(encoding="utf-8")),
            content=item["content"],
''',
'''            expected_sha256=(
                NEW_FILE_PRECONDITION if item["path"] not in tracked
                else sha256_text((ROOT / item["path"]).read_text(encoding="utf-8"))
            ),
            content=item["content"],
''',
    "new-file patch precondition",
)

replace_once(
'''def main():
''',
'''def build_file_patches(changes, tracked, root=ROOT):
    """Build preconditioned patches for tracked edits and exact-granted new files."""
    patches = []
    for item in changes:
        name = item["path"]
        if name not in tracked:
            if not _safe_bootstrap_source(root, name):
                raise ValueError("new-file path lacks an exact bootstrap grant: " + name)
            expected = NEW_FILE_PRECONDITION
        else:
            expected = sha256_text((root / name).read_text(encoding="utf-8"))
        patches.append(FilePatch(path=name, expected_sha256=expected, content=item["content"]))
    return patches


def main():
''',
    "shared final patch builder",
)

replace_once(
'''    patches = [
        FilePatch(
            path=item["path"],
            expected_sha256=(
                NEW_FILE_PRECONDITION if item["path"] not in tracked
                else sha256_text((ROOT / item["path"]).read_text(encoding="utf-8"))
            ),
            content=item["content"],
        )
        for item in changes
    ]
''',
'''    patches = build_file_patches(changes, tracked, root=ROOT)
''',
    "main uses tested final patch builder",
)

replace_once(
'''    last_error = "No provider response."
''',
'''    if bootstrap_targets:
        prompt += (
            "\\nSAFE BOOTSTRAP GRANT (immutable workflow authorization): "
            + ", ".join(bootstrap_targets)
            + ". You may create only one of these exact new files using the full-file changes format. "
            + "Do not invent another path, create directories, overwrite an existing path, or widen this grant. "
            + "All existing-file edits remain subject to the normal tracked-file rules.\\n"
        )
    last_error = "No provider response."
''',
    "bootstrap prompt contract",
)

runner.write_text(source, encoding="utf-8")
print("DW_SAFE_BOOTSTRAP_RUNNER_OVERLAY=APPLIED")
