# POS target readiness preflight — 2026-12-26

## Result

**PASS: the copied DW runner stops before inference when the selected repository has no tracked implementation source.**

**Additional CI validation PASS (2026-12-26):** GitHub Actions run #7 completed successfully with all three jobs green: `target-readiness`, `safe-bootstrap-policy`, and `runner-safe-bootstrap-integration`. Run: https://github.com/denzumaru9/tesdw/actions/runs/51940407705. This validates the test-only overlay and disposable fixture integration against DW `main`; it does not mean the production DW runner has been modified.

GitHub Actions run: https://github.com/denzumaru9/tesdw/actions/runs/51919395785  
Run ID: `51919395785`  
Test branch: `test/qwen-pos-roadmap-autonomous`  
Test commit: `a99a5beeea737b799eb585bf4e27f6a113f45bd8`  
Artifact: `dw-pos-target-readiness-evidence` (ID `17900419090`)

## What was tested

- Checked out the actual `denzumaru9/dw` runner modules at `main`.
- Checked out `denzumaru9/POS-LUCKYBATHGROOMING` at `main` into a disposable workspace.
- Copied the POS roadmap into that workspace.
- Applied `scripts/apply_pos_preflight_guard.py` to the disposable copy of `gemini_runner.py` only.
- Executed the real runner entry point without configuring a model endpoint.
- Verified the runner exited with the expected blocked code and persisted its engineering-memory record.

## Acceptance evidence

- `PRE_INFERENCE_BLOCK=PASS`
- `DURABLE_BLOCKED_LEDGER=PASS`
- `MODEL_INVOCATIONS=0`
- Exactly one ledger record, status `blocked`, task ID `pos-roadmap-preflight-01`.
- No changed files recorded.
- Block category: `no_implementation_targets`.
- Provider: `not_invoked`; generation attempts: `0`.

The workflow job completed successfully, including all verification steps.

## Why the Qwen three-task experiment is paused

The POS repository's tracked tree contains documentation and a GitHub workflow, but no application implementation source or test suite in the runner's allowed implementation paths. A three-task implementation run would invite fabricated paths or documentation-only changes, so it is not a valid test of autonomous coding.

The preceding Qwen run (#2) failed to produce a valid patch: one attempt invented a nonexistent Java path and later attempts returned malformed/truncated JSON. That failure is recorded separately and is not counted as a successful implementation.

## Scope and limitations

- All test-only changes are in `tesdw`; the overlay is applied only inside the disposable POS checkout during CI.
- The official DW repository and POS repository were not modified.
- The official DW `task_target_blocker()` implementation remains unchanged; this experiment proves the overlay behavior, not that the unmodified production runner already has this guard.
- No Qwen model was started in this preflight.
- The experiment PR remains Draft and must not be merged without explicit authorization.

## Next valid gate

Before retrying autonomous implementation against POS, the POS repository must contain real tracked application source and relevant tests in supported paths. Then run a fresh readiness check and only then reconsider the single-Qwen, multi-task recovery experiment.


## Follow-up DW runner audit — safe project bootstrap gap

A read-only source audit of the current DW `main` identified a second, deeper limitation. The patch engine already supports new files through `NEW_FILE_PRECONDITION = "__DW_NEW_FILE__"`, including parent-directory checks, repository-root confinement, no-overwrite behavior, and rollback. However, the generation and execution path prevents that capability from being used:

1. `gemini_runner.py::allowed()` calls `_safe_existing_source(...)`, which requires every target to exist already.
2. Exact-edit and unified-diff normalization both require an existing tracked file; unified diffs explicitly reject add-file operations.
3. The final candidate gate requires every changed path to be in the Git tracked-file set and to exist as a regular file.
4. `validate_patch_locality()` reads the previous file unconditionally, so it also rejects a new target.
5. Patch construction unconditionally reads the previous file to calculate its SHA-256, rather than using the patch engine's new-file precondition.
6. `dw_engine.execution.execute_task_patches()` correctly enforces task-level `allowed_paths`, but it does not distinguish a deliberately authorized new file from an arbitrary path. That distinction must be added before allowing bootstrap writes.
7. `task_target_blocker()` in the production runner is still a no-op; the earlier passing preflight used a test-only overlay and must not be represented as a production fix.

### Required safe-bootstrap design before another model run

- Keep existing-file edits as the default path.
- Permit a new file only when its exact normalized relative path was declared in an immutable, pre-generation task scope; never let model output create or widen that scope.
- Require an approved implementation root and extension, an existing parent directory, no symlink component, no traversal/absolute path, and repository-root confinement.
- Reject sensitive/security/credential paths and package/dependency lockfiles using the existing deny rules.
- Require the exact path to match the task's explicit `allowed_paths`; do not use broad wildcards as an implicit grant for new files.
- For new files, pass `NEW_FILE_PRECONDITION` to the existing atomic patch engine instead of reading a nonexistent file.
- Update candidate validation and locality checks to treat a new file as a distinct create operation, while retaining current checks for existing files.
- Add acceptance tests for: allowed create; undeclared create denied; existing-path overwrite denied; traversal denied; symlink denied; sensitive path denied; missing parent denied; and rollback/no partial writes.
- Run those tests in the disposable `tesdw` workspace against a copied DW checkout. Do not touch official DW/POS repositories or start Qwen until these tests pass.

This audit shows that enabling safe bootstrap is a cross-layer change, not a one-line relaxation of `allowed()`. The current Qwen multi-task trial therefore remains paused.


## Safe-bootstrap policy prototype — acceptance result

Added `scripts/test_safe_bootstrap_policy.py` and a dedicated `safe-bootstrap-policy` workflow job in the experiment branch. The harness imports the copied DW runtime modules and exercises the actual `dw_engine.execution.execute_task_patches()`, `dw_engine.paths.confined_path()`, and `dw_engine.patches.apply_patches()` implementation behind a test-only exact-path authorization wrapper.

Local acceptance run against source snapshots fetched from DW `main`:

- 11 tests passed.
- Allowed new implementation file created through the DW patch engine.
- Undeclared path denied.
- Existing file overwrite denied.
- Traversal and absolute paths denied.
- Symlink component denied.
- Sensitive paths and unapproved extensions/roots denied.
- Missing parent denied.
- Task-level `allowed_paths` independently enforced.
- Injected second-file write failure rolled back the first created file; no partial files remained.
- Output: `SAFE_BOOTSTRAP_ACCEPTANCE=PASS`.

**Important limitation:** this is a policy/patch-engine prototype, not an integration into `gemini_runner.py`. The runner's candidate normalization, target selection, tracked-file gate, locality check, and final patch construction still need a coordinated test-only overlay before the Qwen workflow can use new-file creation. The GitHub Actions safe-bootstrap-policy job subsequently passed in run #7 (see the result section above).

The Qwen multi-task run remains paused. No official DW or POS repository was modified, and PR #4 remains Draft.

## Disposable runner integration prototype — pending CI result

The next layer has now been implemented only in the `tesdw` experiment branch:

- `scripts/apply_pos_safe_bootstrap_overlay.py` applies a fail-closed overlay to a copied `gemini_runner.py` in a disposable fixture. It uses the workflow-provided `DW_BOOTSTRAP_ALLOWED_PATHS` value as an exact, pre-generation grant; it does not let model output widen the grant.
- The overlay wires the grant into target selection, `allowed()`, candidate validation, locality validation, the final tracked-file gate, and `FilePatch` construction using `NEW_FILE_PRECONDITION`.
- New-file grants are restricted to exact normalized paths under approved implementation roots/extensions, with an existing parent directory, no symlink/traversal, no overwrite, and denials for sensitive/security/credential/secret/payment/billing and dependency-manifest/lockfile paths.
- `scripts/test_pos_runner_safe_bootstrap_integration.py` exercises the copied runner's candidate validator through the actual DW atomic patch engine. It checks authorized creation, undeclared-path rejection, existing tracked-file edits, missing-parent/sensitive-path rejection, and the no-overwrite precondition.
- A dedicated `runner-safe-bootstrap-integration` Actions job prepares a disposable source-bearing fixture, applies the overlay, and runs those acceptance tests.

This remains an experiment-only overlay, not an official DW change and not a Qwen run. All three CI jobs passed in run #7, including exact-source overlay application and runner-to-atomic-patch acceptance. The official DW and POS repositories remain untouched, and PR #4 remains Draft.
### Final patch-construction coverage refinement

The disposable integration acceptance test now calls the copied runner's own `build_file_patches()` helper (also used by the runner's main execution path), asserts that an authorized new file receives `NEW_FILE_PRECONDITION`, and passes those exact generated patches into DW's `execute_task_patches()`. This replaces the earlier test's manually assembled `FilePatch`, so the create-only precondition is now covered at the runner patch-construction boundary as well.

Static source matching was replayed sequentially against the current official DW `main` `gemini_runner.py`: all nine overlay replacement anchors matched exactly once in sequence. This is a source-compatibility check, not execution. GitHub Actions run #7 subsequently executed this integration test successfully. The disposable runner integration acceptance is now CI-verified; production DW remains unchanged and Qwen remains paused because the POS target still has no tracked application source.