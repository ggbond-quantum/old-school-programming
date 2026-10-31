# Spec: Review findings remediation

- Date: 2026-10-31
- Status: active
- Review: review-e4fc9f8c-67d5-4b47-bb9b-e24d12dc6bc2

## Background

Remediate only the 48 selected findings from the cumulative review, in P0 → P1 → P2 order. Preserve unrelated uncommitted work. Every finding must first be checked against current code; a valid fix needs targeted RED→GREEN evidence and its own commit limited to that finding. If a finding is already invalid, record the current-code evidence instead of changing it.

The user-approved installation boundary is: managed legacy files may be cleaned before installing the new version; file installation does not create a virtual environment; after files are installed, including installer-driven flows, create it with `uv venv`. Project/user data must survive managed cleanup.

## Acceptance criteria

- [x] F01: Commit snapshots hash complete file contents and reject or recursively cover directories; same-size suffix, binary, and directory cases fail closed with regression tests.
- [x] F02: Approval verifies the exact staged blobs and serializes repository approval so post-check edits cannot be committed.
- [x] F03: Request/run terminal transitions use atomic expected-state claims; concurrent decisions have one winner in tests.
- [x] F04: A post-commit database failure is recoverable and reconciles the real commit with its request.
- [x] F05: SQLite access isolates concurrent request transactions and initializes project connections safely.
- [x] F06: Board mutations serialize read-modify-write and use atomic replacement without duplicate IDs or lost rows.
- [x] F07: Registry mutations use interprocess exclusion and unique temporary files without lost projects.
- [x] F08: Worklog database and JSONL writes have a tested failure-consistency and retry strategy.
- [x] F09: Missing project roots return an API error without recreating directories or databases.
- [x] F10: Duplicate menu codes are rejected before database writes and role synchronization cannot partially commit that role.
- [x] F11: Deleted role packages are reconciled so they cannot be selected for new runs, while historical references remain valid.
- [x] F12: Unknown run IDs produce structured 400/404 responses for both affected creation endpoints.
- [x] F13: Package output validation rejects repository ancestors and payload-source overlaps before any recursive deletion.
- [x] F14: Plugin versions are safe single path components and installation targets cannot escape the plugin registry.
- [x] F15: Reinstall uses staged/rollback behavior so a failure leaves the prior installation intact.
- [x] F16: Reinstall creates a fresh post-copy environment with `uv venv` and installs the new payload dependencies, with tests proving no stale package survives.
- [x] F17: Upgrade replaces managed Node/uv fallback executables and the CLI uses the updated tools.
- [x] F18: Managed files absent from the new payload are removed while registries and user data are preserved.
- [x] F19: `--upgrade` makes runtime code and `runtime.json` coherent without requiring an unrelated `--force` combination.
- [x] F20: Reinstall preserves an existing custom port unless the user explicitly supplies a new one.
- [x] F21: Uninstall stops and waits for the role server before deregistration/deletion and reports cleanup failure honestly.
- [x] F22: `osp install --dry-run --name ...` performs no registry write.
- [x] F23: Default plugin installation resolves home without `USERPROFILE` and handles home-resolution failure cleanly.
- [x] F24: Noninteractive uninstall requires `--yes` or obtains confirmation.
- [x] F25: ARMED scope checks resolve mixed relative/absolute paths against the project root.
- [x] F26: Dependency graphs include nested static imports without inventing dynamic-import edges.
- [x] F27: Bootstrap final failure accounting includes executed install failures but excludes `not_run` rows.
- [x] F28: Multiline board input is rejected or reversibly encoded without corrupting rows.
- [x] F29: Disabled plugins contribute no advertised skills, MCP servers, or domain handoffs.
- [x] F30: Roleloader accepts only complete positive safe-integer IDs.
- [x] F31: Failed server startup terminates/reaps the child or retains a live PID with an explicit error.
- [x] F32: Failed server stop retains the PID file for retry.
- [x] F33: Hook evals fail nonzero exits and malformed JSON per case while continuing the suite.
- [x] F34: Reinitialization prints the effective preserved enforcement mode.
- [x] F35: Initialization Mermaid IDs are collision-safe and labels escape quotes.
- [x] F36: Graph regeneration hints quote paths containing spaces.
- [x] F37: `output_tail` retains the actual final 400 characters.
- [x] F38: Bootstrap enforces one global step budget and reports truncation from original counts.
- [x] F39: Stale view/worklog requests cannot mutate a newer project or tab.
- [x] F40: Out-of-order role activation responses cannot overwrite the latest selection.
- [x] F41: Board add completion preserves text entered while the request was pending.
- [x] F42: Board moves serialize per task and stale reloads cannot replace newer board state.
- [x] F43: Worklog history/search reaches records beyond 200 through pagination or explicit complete retrieval.
- [x] F44: Structured API refusal details survive without JSON-corrupting truncation.
- [x] F45: Both canvases clean up drag state on pointer cancellation and lost capture.
- [x] F46: Both canvases distinguish slow drags from clicks using cumulative displacement.
- [x] F47: Module focus survives resize by stable identity and unpins on the first click.
- [x] F48: Health polling prevents overlap or applies only the latest result.

## Write-back check

- [x] Record the managed-clean-install and post-copy `uv venv` architectural decision in an ADR.
- [x] Update affected installation/runtime conventions and architecture documentation.
- [x] Refresh project structure digests if the final file layout changed.
- [x] Confirm every finding has a commit or a current-code non-applicability rationale, then close the board task.

## Review findings

- [x] [Review][Patch] Serialize worklog ledger append and compensation so a failed writer cannot truncate another writer's committed line [server/worklogs.py:60] — verified by the deterministic same-role race test and 13 targeted passes.
- [x] [Review][Patch] Reconcile the database transaction state on commit exceptions and test immediate same-connection retry plus commit-before-error and commit-after-error cases [server/worklogs.py:64] — verified by direct-retry and committed-row reconciliation tests.
- [x] [Review][Patch] Keep the worklog result read inside the failure-consistency boundary so a post-commit read error cannot invite duplicate retries [server/worklogs.py:90] — verified by the injected result-read failure and same-connection retry test.
- [x] [Review][Patch] Add regression evidence for a partial JSONL write followed by successful compensation and retry [tests/test_worklogs.py:105] — verified by a 12-character partial write, byte restoration, and single-row retry.
- [x] [Review][Patch] Add a real multiprocess register/remove race assertion for registry updates [tests/test_projects.py:195] — verified by four real processes and exact surviving project assertions.
- [x] [Review][Patch] Assert that separate registry writes use distinct temporary paths [tests/test_projects.py:168] — verified by two captured os.replace sources, same-directory assertions, and cleanup checks.
- [x] [Review][Defer] Role sync error reports do not block initialized-state publication [server/app.py:155] — deferred: pre-existing role-validation/reporting policy, not the F05 request-isolation race.
- [x] [Review][Defer] Project initialization locks are process-local [server/app.py:143] — deferred: multi-worker support and its initialization contract are not established by F05's FastAPI thread finding.
- [x] [Review][Defer] A second I/O failure during ledger compensation can mask the original error and leave partial JSONL [server/worklogs.py:83] — deferred: this residual double-fault case needs an outbox/reconciliation policy beyond the current single-fault compensation design.
- [x] [Review][Defer] CLI project rename has a separate unlocked registry read-modify-write [cli/osp.py:185] — deferred: pre-existing caller outside F07's explicit ProjectRegistry.register/remove scope.
- [x] [Review][Defer] osp_init can race an unlocked empty-board creation with add [scripts/osp_init.py:183] — deferred: pre-existing initialization writer outside F06's add/move scope.

### Rejected

- False — deleting a project can leave initialized state only for an already in-flight request [server/app.py:147]; subsequent requests still resolve through the registry and cannot resolve the deleted project.
- Low — Windows lock acquisition retries every OSError indefinitely [scripts/osp_board.py:133]; no permanent error was demonstrated in the supported environment, and adding a new timeout policy is outside this correction.
- Low — atomic replacement can change POSIX file modes [scripts/osp_board.py:108]; this local single-user tool has no demonstrated shared-mode contract requiring a metadata-preservation change here.
- Low — multiprocess tests can leave children running after a timeout [tests/test_board.py:164]; this is test-failure cleanup only and does not affect product behavior or the green evidence.
