# Spec: Role lifecycle — new roles, display renames, work-log inheritance

- Date: 2026-11-03
- Status: active
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (F1, F4)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

The role system supports creating packages (`roleloader new`) and editing a package's display fields, but no document defines what happens when a role's display name changes (for example Winston → Win), how work logs are inherited, or what is forbidden. The convention "role id is stable forever" exists but is not connected to a rename procedure. This task records the policy, documents both the installed `osp` and repo-checkout forms, proves the behavior with tests, and designs (without implementing) a future id-migration tool.

## Acceptance criteria

- [x] C1 ADR `docs/adr/2026-11-03-role-identity-and-rename.md` records the decision: `[role].id` plus the folder name are immutable; display fields (`name`, `title`, `icon`, `role`, `identity`, `communication_style`, `principles`) may change in place; work logs follow `role_id` and always render the current name; deleting a package is not a rename.
- [x] C2 The lifecycle is documented in `skills/roleloader/SKILL.md`, `skills/osp-customize/SKILL.md`, `README.md`, `docs/README.md`, the TRD conventions, and the PRD F1 edge cases, with both `osp ...` and `node scripts/roleloader.mjs ...` forms.
- [x] C3 `tests/test_role_lifecycle.py` proves: a display-name edit keeps every work log and the activation bundle; a new package syncs into the list with zero logs; removing a package marks it inactive while its logs remain queryable by the old id.
- [x] C4 `docs/plans/2026-11-03-role-id-migration.md` is a proposed phase-2 design covering CLI/API shape, filesystem and SQLite migration, JSONL ledger movement, workflow runs/commit requests, multi-project boundaries, rollback, dry-run, and acceptance tests. No migration code is implemented in this task.
- [x] C5 Evidence: `uv run pytest` and `node --test` are green; the new test fails before the documented behavior is implemented (if code changes are needed) or passes as a characterization test; the kanban row moves to done through its gate.
- [x] C6 Write-back: TRD/PRD/README updates are present; `python scripts/osp_init.py` runs after the new test/doc files; the Spec and `.osp/plan.md` are checked.

## Write-back check

- [x] New decision? → ADR 2026-11-03-role-identity-and-rename.
- [x] Architecture or conventions changed? → TRD conventions + architecture boundary line.
- [x] Commands changed? → `skills/roleloader` and `skills/osp-customize` document `osp`/repo forms; no command code changes.
- [x] Project structure changed? → `python scripts/osp_init.py`; kanban row to done.

## Out of scope

- Implementing the id-migration tool (phase-2 design only).
- Console role editing, aliases, name-history snapshots, or merging two roles.
- Changing the role schema or database.
