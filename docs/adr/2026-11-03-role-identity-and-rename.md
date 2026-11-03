# ADR: Role identity, display renames, and work-log inheritance

- Date: 2026-11-03
- Status: accepted; id-migration tool implemented 2026-11-03 (phase 2)

## Context

Role packages live at `roles/<id>/` with `role.toml` and `SKILL.md`. The database indexes the profile and menu; work logs, commit requests, and workflow runs reference `role_id`. The TRD convention already said the role id is stable forever, but no document explained how to rename a persona (for example Winston → Win), what happens to the work logs, or whether deleting and recreating a package is an acceptable rename.

The current behavior is split:

- `roleloader new <id>` scaffolds a package; `sync` upserts profile and menu changes.
- Editing `[role].name` and running `sync` updates the display name while every work log remains attached to the same `role_id`; the console and activation bundle resolve the current name.
- Changing the directory or `[role].id` does not rename a role. `sync` sees the old source directory missing and marks the old row `active = 0`; the new id is a fresh role with zero logs. Work logs, commit requests, workflow-run role arrays, and `.osp/roles/<id>/worklog.jsonl` all stay on the old id. The role list and activation endpoint hide inactive rows, so logs become unreachable through the role.
- There is no alias, merge, or name-history mechanism.

## Decision

1. **The role id changes only through the migration tool.** `[role].id` and the folder name `roles/<id>/` must always match. An ad-hoc edit of either is not a rename and is forbidden; the only supported id change is the explicit, transactional tool below. Display renames never touch the id.
2. **Display fields are editable in place.** `name`, `title`, `icon`, `role`, `identity`, `communication_style`, and `principles` may change. The procedure is: edit `roles/<id>/role.toml`, keep `[role].id`, run `roleloader sync` (or `osp sync`), then verify with `roleloader load <id> --json` (or `osp load <id> --json`).
3. **Work logs follow the id.** A display rename does not move, rewrite, or migrate logs. Work logs, commit requests, and run records continue to reference the same `role_id`; the current name is resolved at read time, so historical logs display the current name. No name snapshot is stored.
4. **A new role starts empty.** `roleloader new <id>` (or `osp new <id>`) plus `sync` adds a profile with zero work logs. It does not inherit another role's logs. If a successor role ever needs to inherit a predecessor's history, that is a separate migration, not a rename.
5. **Deleting a package is retirement, not rename.** Removing `roles/<id>/` makes the next `sync` mark the row `active = 0`. Its logs remain in the database and remain queryable by the old `role_id`, but the role disappears from the role list and activation endpoint. This is useful for retirement and dangerous as a rename shortcut.
6. **Id migration is an explicit, transactional tool (implemented, phase 2).** It is separate from the display-rename path and never runs as a side effect of `sync`. The contract:
   - **Commands:** installed `osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]`; repo checkout `node scripts/roleloader.mjs rename-role <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]`.
   - **API:** `POST /api/roles/{old_id}/rename` with `{"new_id": "...", "dry_run": true|false}` returns the old/new id, the dry-run flag, per-table counts (`menu`, `worklogs`, `commit_requests`, `runs`), and the `role_events` id on apply.
   - **Database:** one SQLite transaction inserts the new role row, moves `role_menu`, `worklogs`, and `commit_requests`, rewrites every `workflow_runs.roles` array, deletes the old row, and records a `role_events` `id_rename` row. A dry run reads the same counts and changes nothing.
   - **Filesystem (CLI):** backs up `roles/<old>` and `.osp/roles/<old>` under `.osp/migrations/<timestamp>-<old>/`, takes `.osp/roles.migration.lock`, `git mv` (or plain rename) the package and the JSONL ledger, rewrites `[role].id` and the `SKILL.md` references, calls the API, and restores the files if the database call fails. `--dry-run` prints the plan and changes nothing; `--yes` is required for a real run, and the commit still goes through the normal request/approve gate.
   - **Scope and refusals:** project roles only. Runtime/default roles return 409. Invalid or same id → 400, unknown old id → 404, existing target row → 409. No alias table: after migration, the old id returns 404 and historical work logs show the new id.
7. **The display-rename policy is unchanged.** Items 2–5 above remain the normal path; the migration tool exists only for the rare deliberate id change.

## Alternatives considered

- **Delete the old package and create a new id** — rejected: strands logs and requests on an inactive id, breaks the console role lookup, and looks like a rename while destroying continuity.
- **Change `[role].id` without renaming the folder** — rejected: `scan_roles` keys packages by the id field, so the old row stays active against the same source path while a second id appears; the index becomes ambiguous.
- **Store a name snapshot on every work log** — rejected for now: the product decision is "current name at read time"; adding a snapshot would require a schema change and a backfill without a user need.
- **Alias table from old id to new id** — rejected: the phase-2 tool performs an explicit migration instead, and the old id returns 404 afterwards. Add an alias table only if a real need for old links appears.

## Consequences

- Positive: display renames are a one-line edit plus `sync`; logs stay attached with no migration; the console and activation bundle immediately show the new name; no schema change. A deliberate id change is now possible without stranding logs: `role_events` records it, every log/request/run follows the new id, and the package plus ledger move with a backup and rollback.
- Negative: past logs show the current name, not the name used when the work was done; an id change is a deliberate, confirmed migration (`--yes`) and old ids stop resolving (no aliases). Migration is limited to project roles and leaves the commit to the normal gate.
- Follow-up: keep the display-rename path separate; extend the tool only if merges or aliases become a real requirement (both are out of scope).
