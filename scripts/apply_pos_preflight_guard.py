#!/usr/bin/env python3
"""Apply a disposable-target readiness guard to the copied DW runner only."""
from pathlib import Path

runner = Path("pos-target/gemini_runner.py")
text = runner.read_text(encoding="utf-8")

old_import = "from engineering_memory import load_memory, record_run"
new_import = "from engineering_memory import load_memory, record_run, mark_latest"
assert text.count(old_import) == 1, "DW memory import changed; refusing an ambiguous overlay"
text = text.replace(old_import, new_import, 1)

old_blocker = '''def task_target_blocker(task, tracked):
    """No application-specific target assumptions exist in standalone DW."""
    return None
'''
new_blocker = '''def task_target_blocker(task, tracked):
    """Fail closed when a coding task has no existing tracked implementation target."""
    source_extensions = {
        ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".kt", ".java",
        ".cpp", ".cc", ".cxx", ".h", ".hpp", ".hh", ".hxx", ".sql", ".sh",
        ".html", ".htm", ".css", ".scss", ".xml",
    }
    candidates = []
    for name in tracked:
        path = PurePosixPath(name)
        parts = {part.lower() for part in path.parts}
        is_test = (
            bool(parts & {"test", "tests", "spec", "specs"})
            or path.name.lower().endswith((".test.py", ".spec.py", "_test.py",
                                           ".test.js", ".spec.js", ".test.ts", ".spec.ts",
                                           "test.java", "test.kt"))
        )
        if (path.suffix.lower() in source_extensions and not is_test
                and allowed(name)):
            candidates.append(name)
    if not candidates:
        return (
            "No tracked in-scope implementation source exists. "
            "The target repository currently contains documentation/workflow files only; "
            "DW must not invent source paths or ask the model to generate a patch. "
            "Add real application source before scheduling implementation tasks."
        )
    return None
'''
assert text.count(old_blocker) == 1, "DW target blocker changed; refusing an ambiguous overlay"
text = text.replace(old_blocker, new_blocker, 1)

old_main = '''    target_blocker = task_target_blocker(task, tracked)
    if target_blocker:
        stop(target_blocker)
'''
new_main = '''    target_blocker = task_target_blocker(task, tracked)
    if target_blocker:
        record_run(
            memory_path,
            task=task,
            summary="Blocked before inference because no tracked implementation target exists.",
            files=[],
            validation_feedback=target_blocker,
            status="started",
        )
        mark_latest(memory_path, "blocked", target_blocker)
        failure = {
            "status": "blocked",
            "failure_category": "no_implementation_targets",
            "task_summary": task[:180],
            "generation_attempts": 0,
            "provider": "not_invoked",
            "evidence": target_blocker,
            "owner_input_required": False,
        }
        report_path = state_dir / "generation-blocked.json"
        report_path.write_text(json.dumps(failure, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
        print("DW_GENERATION_BLOCKED=" + json.dumps(failure, ensure_ascii=False))
        raise SystemExit(2)
'''
assert text.count(old_main) == 1, "DW main blocker call changed; refusing an ambiguous overlay"
text = text.replace(old_main, new_main, 1)
runner.write_text(text, encoding="utf-8")
print("DW_TARGET_READINESS_OVERLAY=APPLIED")
