# ADR: Role identity, display renames, and work-log inheritance

- Date: 2026-11-03
- Status: accepted

## Context

Role packages live at `roles/<id>/` with `role.toml` and `SKILL.md`. The database indexes the profile and menu; work logs, commit requests, and workflow runs reference `role_id`. The TRD convention already said the role id is stable forever, but no document explained how to rename a persona (for example Winston → Win), what happens to the work logs, or whether deleting and recreating a package is an acceptable rename.

The current behavior is split:

- `roleloader new <id>` scaffolds a package; `sync` upserts profile and menu changes.
- Editing `[role].name` and running `sync` updates the display name while every work log remains attached to the same `role_id`; the console and activation bundle resolve the current name.
- Changing the directory or `[role].id` does not rename a role. `sync` sees the old source directory missing and marks the old row `active = 0`; the new id is a fresh role with zero logs. Work logs, commit requests, workflow-run role arrays, and `.osp/roles/<id>/worklog.jsonl` all stay on the old id. The role list and activation endpoint hide inactive rows, so logs become unreachable through the role.
- There is no alias, merge, or name-history mechanism.

## Decision

1. **The role id is immutable.** `[role].id` and the folder name `roles/<id>/` must always match; changing either is not a rename and is forbidden. There is no supported id rename in this milestone.
2. **Display fields are editable in place.** `name`, `title`, `icon`, `role`, `identity`, `communication_style`, and `principles` may change. The procedure is: edit `roles/<id>/role.toml`, keep `[role].id`, run `roleloader sync` (or `osp sync`), then verify with `roleloader load <id> --json` (or `osp load <id> --json`).
3. **Work logs follow the id.** A display rename does not move, rewrite, or migrate logs. Work logs, commit requests, and run records continue to reference the same `role_id`; the current name is resolved at read time, so historical logs display the current name. No name snapshot is stored.
4. **A new role starts empty.** `roleloader new <id>` (or `osp new <id>`) plus `sync` adds a profile with zero work logs. It does not inherit another role's logs. If a successor role ever needs to inherit a predecessor's history, that is a separate migration, not a rename.
5. **Deleting a package is retirement, not rename.** Removing `roles/<id>/` makes the next `sync` mark the row `active = 0`. Its logs remain in the database and remain queryable by the old `role_id`, but the role disappears from the role list and activation endpoint. This is useful for retirement and dangerous as a rename shortcut.
6. **Id migration is deferred.** If a future requirement genuinely needs `architect` → `win`, it must be a separate, explicit, transactional migration covered by `docs/plans/2026-11-03-role-id-migration.md`. It must move the package directory and ledger, migrate work logs, commit requests, and workflow-run role arrays, and be tested in a temporary project. It is not part of the display-rename path.

## Alternatives considered

- **Delete the old package and create a new id** — rejected: strands logs and requests on an inactive id, breaks the console role lookup, and looks like a rename while destroying continuity.
- **Change `[role].id` without renaming the folder** — rejected: `scan_roles` keys packages by the id field, so the old row stays active against the same source path while a second id appears; the index becomes ambiguous.
- **Store a name snapshot on every work log** — rejected for now: the product decision is "current name at read time"; adding a snapshot would require a schema change and a backfill without a user need.
- **Alias table from old id to new id** — deferred to the phase-2 design; the current decision prefers an explicit migration over silent aliasing.

## Consequences

- Positive: display renames are a one-line edit plus `sync`; logs stay attached with no migration; the console and activation bundle immediately show the new name; no schema change.
- Negative: past logs show the current name, not the name used when the work was done; an id change is deliberately unsupported and needs the phase-2 tool.
- Follow-up: implement the phase-2 id-migration tool only when a real id rename appears; until then, the ADR and the plan are the contract.
