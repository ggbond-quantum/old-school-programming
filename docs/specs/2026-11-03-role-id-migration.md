# Spec: Role-id migration tool (phase 2)

- Date: 2026-11-03
- Status: active
- traces_to: ADR docs/adr/2026-11-03-role-identity-and-rename.md; design docs/plans/2026-11-03-role-id-migration.md
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

Display renames are TOML edits plus `sync`; role ids were declared immutable. This milestone implements the separate, explicit id-migration tool: a SQLite transaction that moves menus, work logs, commit requests, and run role arrays, plus a CLI that moves the package directory and the JSONL ledger with backup, dry-run, and rollback.

## Contract (implemented)

- **Installed command:** `osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]`
- **Repo command:** `node scripts/roleloader.mjs rename-role <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]`
- **API:** `POST /api/roles/{old_id}/rename` with `{"new_id": "...", "dry_run": true|false}`; returns `{old_id, new_id, dry_run, updated: {menu, worklogs, commit_requests, runs}, event_id}`.
- **Database:** one transaction inserts the new role, moves `role_menu`/`worklogs`/`commit_requests`, rewrites `workflow_runs.roles`, deletes the old row, and records a `role_events` `id_rename` row; a dry run changes nothing.
- **CLI:** backs up `roles/<old>` and `.osp/roles/<old>` under `.osp/migrations/<timestamp>-<old>/`, uses `.osp/roles.migration.lock`, `git mv` (or rename) the package and ledger, rewrites `[role].id` and `SKILL.md` references, calls the API, rolls the files back if the call fails, requires `--yes` unless `--dry-run`, and leaves the commit to the normal request/approve gate.
- **Scope:** project roles only; runtime/default roles return 409; no aliases; the old id returns 404 after migration; historical work logs show the new id.
- **Refusals:** invalid or same id → 400, unknown old id → 404, existing target → 409, runtime role → 409.

## Acceptance criteria

- [x] C1 `role_events` exists; `roles.rename_role` is a single transaction that inserts the new id, moves menus/worklogs/commit_requests, rewrites `workflow_runs.roles`, deletes the old row, and records `id_rename`; a dry run changes nothing.
- [x] C2 `POST /api/roles/{old}/rename` accepts `{new_id, dry_run}` and returns counts; invalid/same id → 400, unknown old → 404, target exists → 409, non-project/runtime role → 409.
- [x] C3 `roleloader rename-role <old> <new> [--dry-run] [--yes]` moves `roles/<old>` with `git mv` (or rename), rewrites `role.toml` id and `SKILL.md` references, moves `.osp/roles/<old>/worklog.jsonl`, keeps a backup, uses a migration lock, and rolls files back if the DB call fails; `osp role-rename` delegates to it; help lists it.
- [x] C4 Tests: pytest covers dry-run/apply/refusals/scope and schema; node tests cover the rewrite helpers and help; a temp-project CLI smoke proves files, JSONL, DB, and commit gate.
- [x] C5 Docs: ADR/plan/notes updated from “deferred” to implemented; README/docs/skills/TRD/PRD list the command; kanban row done; `osp_init` refreshed.
- [x] C6 Full pytest and node:test suites pass with real output recorded.

## Write-back check

- [x] ADR/plan updated; design plan marked implemented.
- [x] TRD API/module/conventions and README/docs/skills updated.
- [x] `python scripts/osp_init.py`; kanban row to done.

## Out of scope

- Aliases for old ids, merging two roles, name-history snapshots, console editing.
- Migrating runtime/default roles (project roles only).
