# Review: role-id migration tool (run 27)

- Date: 2026-11-03
- Run: 27 (role: reviewer)
- Verdict: **FAIL** — the primary path (dry run, apply, DB move, backup, commit gate) is green, but two contract defects remain (D1, D2).

## Commands and exact results

1. `.venv\Scripts\python.exe -m pytest -q` → `256 passed, 1 warning in 112.97s` (only a Starlette `httpx` deprecation warning).
2. Dev-mode node suite: `.osp/config.json` copied to `%TEMP%\osp-review-config.json`, removed, `node --test` → `tests 57, pass 57, fail 0, cancelled 0, skipped 0, todo 0, duration 13231.067 ms`; config then restored, `Test-Path` true and `hash_match=True` (SHA256 before/after). Needed because the installed runtime's port wins over the fake-server test's `OSP_ROLE_PORT`.
3. CLI smoke in a temp git project: PASS (details below).

## CLI smoke (temp project, port 6679)

Setup: fresh `git init` repo; `roles/architect` copied and committed (`role.toml`, `SKILL.md`, `.osp/roles/architect/worklog.jsonl`); server started with `OSP_ROOT=<temp>`, `OSP_ROLE_DB=<temp>/.osp/roles.db`, `OSP_ROLE_PORT=6679`, `/api/health` 200. One DB work log was seeded via `POST /api/worklogs` (sync does not import JSONL ledgers), then the ledger was rewritten to the single pre-migration line.

- `node scripts/roleloader.mjs rename-role architect win --project <temp> --yes` → exit 0. Dry run first: `updated {menu 2, worklogs 1, commit_requests 0, runs 0}`, `event_id null`; apply: same counts, `event_id 1`.
- Checked true: `roles/win/role.toml` has `id = "win"`; `roles/architect` gone; `SKILL.md` has 1 `roles/win/` and 0 `roles/architect/`; `.osp/roles/win/worklog.jsonl` exists with the original line; `.osp/roles/architect` gone; `GET /api/roles/win` 200; `GET /api/roles/architect` 404; `/api/worklogs?role_id=win` returns the pre-migration summary, architect returns `[]`; backup `roles/` + `ledger/` under `.osp/migrations/2026-11-03T09-07-50-508Z-architect`; `.osp/roles.migration.lock` absent.
- `request --project <temp> --role win --task "Verify id migration" --message "Migrate architect to win" --files roles/win/role.toml,roles/win/SKILL.md,.osp/roles/win/worklog.jsonl --evidence ...` → id 1, pending; `approve 1 --project <temp>` → committed `677fb35 "Migrate architect to win"` (3 files, 77 insertions).

Setup findings (not product defects, but they break the literal smoke recipe): the server indexes its own checkout's `roles/` in legacy mode (`server/app.py:17,87,105`), so a server rooted elsewhere plus `--project <dir>` is refused with `HTTP 409 ROLE_MIGRATION_SCOPE`. The smoke copied `server/` into the temp checkout so `DEFAULT_ROLES_DIR` = `<temp>/roles`. Also `approve` must carry `--project <temp>`; without it the CLI falls back to the repo `.osp/config.json` (machine runtime, port 6677) and reads a foreign request id (`REQUEST_NOT_PENDING: status is 'rejected'` — verified against machine request 1).

## Defects (reported, not fixed)

- **D1** `scripts/roleloader.mjs:821-830` — `moveRolePath` runs `git mv` whenever `.git` exists and has no plain-rename fallback. With an untracked package/ledger the rename aborts: exit 1, `error: Command failed: git mv roles\architect roles\win`; files rolled back (architect intact, no `win`, lock released, DB untouched). Violates Spec C3 "git mv (or plain rename)". The message also hides git's stderr (`stdio: "ignore"`, line 825).
- **D2** The tool's own next-step hint (`roleloader.mjs:931-933`) lists only the new files, so the gated commit adds `roles/win` + ledger but never deletes the old paths. After the approved commit, `git ls-tree -r HEAD` still lists `roles/architect/SKILL.md`, `roles/architect/role.toml` and `.osp/roles/architect/worklog.jsonl`, and `git status` shows those three as staged `D`. A fresh clone therefore re-syncs `architect` as active, so the ADR's "old id returns 404 after migration" holds only in the migrated worktree.
- **D3** (minor) The JSONL ledger is moved but its lines keep `"role_id":"architect"` while the DB says `win`; a future ledger import would resurrect the old id.
- **D4** (test gap) `tests/test_role_rename.py` covers the DB/API only; no automated test exercises the CLI file move, ledger move, backup or commit gate (Spec C4's temp-project CLI smoke).

## Engineer's machine-mode resync-order note

Confirmed by code: the dry run runs before any move (`roleloader.mjs:876-885` before `906`/`922`). That order is required in machine mode because a project's first API call syncs its roles once (`server/app.py:152-163,172`); syncing after the move would index `win` and make `architect` unknown (404). Legacy mode syncs at startup (`server/app.py:105`). The smoke's dry-run counts (`menu 2, worklogs 1`) prove the old package was still indexed at dry-run time.

## Residual risks

- Rollback restores the worktree only (`restoreFromBackup`, `roleloader.mjs:832-841`, no index reset): after a successful `git mv` plus a failed API call the index keeps the staged rename while the files are back, leaving the tree dirty for the next commit gate.
- A failed apply leaves the `.osp/migrations/<stamp>-<old>/` backup and a stray `.osp/roles/<old>/worklog.lock` behind; a stale `.osp/roles.migration.lock` blocks later attempts until removed.
- No alias table: external links to the old id break by design.
