# Plan: Phase 2 — role-id migration tool (proposed, not implemented)

- Date: 2026-11-03
- Status: proposed
- Related: ADR docs/adr/2026-11-03-role-identity-and-rename.md; Spec docs/specs/2026-11-03-role-lifecycle.md

## Goal

Design an explicit, reversible tool for the rare case where a role id must change (for example `architect` → `win`), while preserving every work log, commit request, workflow run, and JSONL ledger record. This document is a design, not an implementation; the current milestone forbids id renames.

## Non-goals

- Display-name renames (already supported by editing `[role].name` and running `sync`).
- Merging two roles, aliasing old ids in the console, or storing historical name snapshots.
- Migrating the machine runtime's default roles; only project role packages are in scope.

## Command and API shape

```bash
# installed environment
osp role-rename <old-id> <new-id> --project <id|path> [--dry-run] [--yes]

# repo checkout
node scripts/roleloader.mjs rename-role <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]
```

- `--dry-run` prints the full plan and changes nothing.
- Without `--yes`, print the plan and require interactive confirmation.
- The command refuses if: old id is not active, new id is not a lowercase slug, the new folder exists, the target has any rows, a ledger exists at the target path, or the project is not resolved.
- Exit codes: 0 success, 1 refused with a reason, 2 usage.

Server endpoint:

```http
POST /api/roles/{old_id}/rename
Content-Type: application/json

{"new_id": "win", "dry_run": false}
```

The endpoint owns the SQLite migration; the CLI owns filesystem moves and the backup. The endpoint returns `{old_id, new_id, dry_run, updated: {roles, menu, worklogs, commit_requests, runs}, event_id}`.

## Filesystem migration (CLI)

1. Resolve the project and take an exclusive migration lock (`.osp/roles.migration.lock`).
2. Validate `roles/<old>/` exists and `roles/<new>/` does not.
3. Back up `roles/<old>/` and `.osp/roles/<old>/` to `.osp/migrations/<timestamp>-<old>/`.
4. `git mv roles/<old> roles/<new>` when the project is a git repo; otherwise `Path.rename`.
5. Rewrite only these strings:
   - `[role].id = "<old>"` → `"<new>"`;
   - `roles/<old>/` → `roles/<new>/` in `SKILL.md`;
   - `load <old>` → `load <new>` in `SKILL.md` where present.
   Show the diff; do not rewrite unrelated text.
6. If `.osp/roles/<old>/` exists, `git mv` it to `.osp/roles/<new>/`; if not, create nothing. The ledger content is unchanged.
7. Call the server migration endpoint. On any error, restore files from the backup and remove the new paths; report the failure without touching the database (the server transaction rolled back).

## SQLite migration (server, one transaction)

Use `BEGIN IMMEDIATE` plus `PRAGMA defer_foreign_keys = ON` for the transaction; foreign keys are re-checked at commit.

1. Verify old is `active = 1`, new has no row, and no `role_menu` row exists for the new id.
2. Read the old role row and insert the new row with the same profile fields, `source_path` updated to `roles/<new>`, `active = 1`.
3. `UPDATE role_menu SET role_id = ? WHERE role_id = ?` (menu codes unchanged).
4. `UPDATE worklogs SET role_id = ? WHERE role_id = ?` (all history follows the id).
5. `UPDATE commit_requests SET role_id = ? WHERE role_id = ?` (pending, committed, and rejected all migrate).
6. For each `workflow_runs.roles` JSON array, replace the old id with the new id; write the array back only when it changed.
7. Delete the old `roles` row (after its children have moved).
8. Insert a `role_events` row `{event: "id_rename", old_id, new_id, at, run_id}`.
9. Commit. On any failure, roll back; the CLI restores files.

Schema addition (phase 2):

```sql
CREATE TABLE IF NOT EXISTS role_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  event TEXT NOT NULL CHECK (event IN ('id_rename', 'merge')),
  old_id TEXT NOT NULL,
  new_id TEXT NOT NULL,
  at TEXT NOT NULL,
  run_id INTEGER REFERENCES workflow_runs(id)
);
```

No alias table is introduced. After migration, `GET /api/roles/<old>` returns 404; every record lives under the new id. If future users need old links to keep working, add an alias table as a separate decision.

## Commit gate

The migration command does not commit DB state (runtime data). The files are committed through the normal gate:

```bash
node scripts/roleloader.mjs request --role <new-id> --run <run-id> \
  --task "Rename role id <old> -> <new>" \
  --message "Rename role <old> to <new>" \
  --files "roles/<new>/role.toml,roles/<new>/SKILL.md,.osp/roles/<new>/worklog.jsonl" \
  --evidence "<migration test output>"
```

The main agent approves; the server commits exactly those files. If the gate fails, the migration is already complete in the filesystem and database — retry the request or revert with a new migration; never leave a half-committed tree.

## Multi-project boundaries

- The command operates on one selected project: `--project` → `OSP_PROJECT` → `./.osp/config.json` → dev-mode cwd.
- Each project has its own `roles/`, `.osp/roles.db`, ledger, commit requests, and runs; a rename in project A does not touch project B.
- Runtime default roles are read-only baseline; a project role overrides the same id. Do not migrate runtime roles.
- The server endpoint receives `?project=<id>`; a missing project resolves by the existing `OSP_PROJECT` → sole-project rule.

## Rollback and recovery

- Files: the backup directory is the source of truth until the DB transaction commits. On DB failure, restore both `roles/<old>/` and `.osp/roles/<old>/`.
- DB: a single transaction; no partial rows. If the server dies mid-transaction, SQLite rolls back on reopen.
- After DB commit, the migration is authoritative even if the git commit is pending; retry the commit request rather than rerunning the rename.
- A second run of the same command must refuse (old missing / new exists) rather than half-apply.
- Keep the backup until the commit gate succeeds; then remove `.osp/migrations/<timestamp>-<old>/`.

## Acceptance tests (phase 2)

1. Temp project + temp DB with two work logs, one pending request, one run whose `roles` contains the old id.
2. Migration: old id 404, new id returns the profile, activation bundle retains both logs, worklogs list count unchanged, request role is new, run roles contain new, JSONL moved with identical lines.
3. `--dry-run` leaves filesystem, DB, and JSONL byte-identical.
4. Refuse cases: unknown old, invalid new slug, new folder exists, new DB row exists, target ledger exists — each exits 1 with a reason.
5. Injected DB failure restores the files and leaves the old id intact.
6. Commit gate request lists only the migrated files; approve produces a commit; reject leaves the tree unchanged.
7. Display-name rename regression (already covered by `tests/test_role_lifecycle.py`) still passes.

## Phases

1. **P1 — contract:** accept a Spec and update this plan; no code.
2. **P2 — server:** `server/roles.py` migration function + `POST /api/roles/{id}/rename`; `role_events` schema; pytest for counts, refusal, rollback.
3. **P3 — CLI:** `rename-role`/`osp role-rename` with dry-run, confirmation, backup, filesystem moves, diff, server call, commit request; node tests and a temp-project smoke.
4. **P4 — surface:** console needs no change if no alias; document the 404 for old ids. Add an alias table only if a real need appears.
5. **P5 — release:** README/docs/TRD, installer payload refresh, retro.

## Open decisions before implementation

- Alias vs 404 for old ids (recommended: 404 first; alias only on demand).
- Whether `workflow_runs.roles` should be rewritten (recommended: yes, so historical runs resolve the live role) or preserved as historical text.
- Whether pending commit requests may be migrated (recommended: yes; the request's role id follows the role).
- Whether to support a merge (`source` into `target`) in the same tool (recommended: separate decision and separate event type).
