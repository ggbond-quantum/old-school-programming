# Plan: Phase 2 — role-id migration tool (implemented)

- Date: 2026-11-03
- Status: implemented (phase 2); tests in `tests/test_role_rename.py`
- Related: ADR docs/adr/2026-11-03-role-identity-and-rename.md; Spec docs/specs/2026-11-03-role-id-migration.md

## Goal

Implement an explicit, reversible tool for the rare case where a role id must change (for example `architect` → `win`), while preserving every work log, commit request, workflow run, and JSONL ledger record. The tool is separate from the display-rename path and never runs implicitly.

## Non-goals

- Display-name renames (already supported by editing `[role].name` and running `sync`).
- Merging two roles, aliasing old ids in the console, or storing historical name snapshots.
- Migrating the machine runtime's default roles; only project role packages are in scope.

## Command and API shape

```bash
# installed environment
osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]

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

The endpoint owns the SQLite migration; the CLI owns filesystem moves and the backup. The endpoint returns `{old_id, new_id, dry_run, updated: {menu, worklogs, commit_requests, runs}, event_id}`. Refusals carry the HTTP status: invalid or same id → 400, unknown old id → 404, existing target → 409, runtime/default role → 409.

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

One transaction with `PRAGMA defer_foreign_keys = ON`; foreign keys are re-checked at commit. The whole function is a no-op until the transaction opens, so a refusal leaves the database untouched.

1. Reject a non-slug or same id (400), an unknown/inactive old id (404), an existing target row (409), and a role whose package is outside the project's `roles/` directory (409).
2. Read the old role row and insert the new row with the same profile fields, `source_path` updated to `roles/<new>`, `active = 1`.
3. `UPDATE role_menu SET role_id = ? WHERE role_id = ?` (menu codes unchanged).
4. `UPDATE worklogs SET role_id = ? WHERE role_id = ?` (all history follows the id).
5. `UPDATE commit_requests SET role_id = ? WHERE role_id = ?` (pending, committed, and rejected all migrate).
6. For each `workflow_runs.roles` JSON array containing the old id, replace it with the new id and write the array back.
7. Delete the old `roles` row (after its children have moved).
8. Insert a `role_events` row `{event: "id_rename", old_id, new_id, at}`.
9. Commit. On any failure, roll back; the CLI restores files.

Dry-run runs the same validation and counts and returns before the transaction opens, so nothing changes.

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

No alias table is introduced. After migration, `GET /api/roles/<old>` returns 404; every record lives under the new id, and historical work logs show the new id. If future users need old links to keep working, add an alias table as a separate decision.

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

- Files: the backup directory is the source of truth until the DB transaction commits. On DB failure, restore both `roles/<old>/` and `.osp/roles/<old>/` and remove the new paths.
- DB: a single transaction; no partial rows. If the server dies mid-transaction, SQLite rolls back on reopen.
- After DB commit, the migration is authoritative even if the git commit is pending; retry the commit request rather than rerunning the rename.
- A second run of the same command must refuse (old missing / new exists) rather than half-apply.
- The backup under `.osp/migrations/<timestamp>-<old>/` stays as recovery evidence until the operator removes it after a successful commit gate; the tool never deletes it on its own.

## Tests (phase 2)

Server coverage is delivered in `tests/test_role_rename.py`:

1. Temp project + temp DB with a work log, a pending request, and a run whose `roles` contains the old id.
2. Dry-run returns `{menu, worklogs, commit_requests, runs}` counts and leaves the profile, logs, requests, and run arrays unchanged; the new id is still 404.
3. Apply: old id 404, new id returns the profile and menu, work logs list count unchanged under the new id, request role is new, run roles contain the new id, and the old `roles` row is gone.
4. Refusals: invalid or same id → 400, unknown old id → 404, existing target → 409, runtime role → 409.
5. `role_events` contains one `id_rename` row with the old and new id.
6. Display-name rename regression (`tests/test_role_lifecycle.py`) still passes.

CLI coverage is delivered in `tests/test_cli_rename.py` (2 passed): a temp server built with `create_app(root=temp, roles_dir=temp/roles, ...)`, `rename-role architect win --yes`, file/ledger/DB checks, request/approve with new+old paths, and `git ls-tree` proving the old paths are gone; a second case proves the plain-rename fallback for an untracked package. `tests/roleloader.test.mjs` covers the rewrite helpers, help, and refusal paths.

## Phases

1. **P1 — contract:** Spec and plan accepted.
2. **P2 — server (delivered):** `server/roles.py` `rename_role` + `POST /api/roles/{old_id}/rename`; `role_events` schema; pytest for counts, refusal, scope.
3. **P3 — CLI (delivered):** `rename-role`/`osp role-rename` with dry-run, `--yes`, backup, lock, filesystem moves, rewrite, server call, rollback; node tests and a temp-project CLI test.
4. **P4 — surface (delivered):** console needs no change (no alias); the old-id 404 is documented.
5. **P5 — release (delivered in this slice):** README/docs/TRD updated; installer payload refresh and retro follow the release.

## Delivery evidence

- Full pytest: **258 passed, 1 warning** (`tests/test_role_rename.py`, `tests/test_cli_rename.py`, `tests/test_db.py` included).
- Node suite in dev mode (`.osp/config.json` set aside): **57 passed, 0 failed**; the default-config run has one pre-existing port-resolution failure in the board fake-server test, unrelated to this change.
- CLI smoke: `rename-role architect win --yes` → old 404, new 200, ledger moved, request/approve commit `b17288e` with `git ls-tree` showing only new paths.
- Gate commits: `56ee201` docs, `bc8413d` server/API, `9710521` CLI, `8350bfb` review, `9b21788` remediation, `d4b311c` re-review PASS.
- Residual risks: rollback restores the worktree but may leave git index state after a failed apply; backups and a stray `worklog.lock` remain on failed runs; a stale `.osp/roles.migration.lock` blocks retries; no aliases; legacy single-root `--project <dir>` can hit `409 ROLE_MIGRATION_SCOPE` when the server indexes a different roles directory.

## Decisions taken

- Old ids return 404; no alias table (add one only on demand as a separate decision).
- `workflow_runs.roles` is rewritten so historical runs resolve the live role.
- Pending, committed, and rejected commit requests all migrate; the request's role id follows the role.
- Merging two roles stays out of scope (separate decision and event type).
- Only project roles migrate; runtime/default roles are read-only and refused with 409.
