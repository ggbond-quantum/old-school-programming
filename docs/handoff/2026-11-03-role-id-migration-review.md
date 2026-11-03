# Review: role-id migration tool (run 27)

- Date: 2026-11-03
- Run: 27 (role: reviewer)
- Re-review after remediation commit `9b21788` (request 114)
- Verdict: **PASS** — D1–D4 are closed or covered by automated tests; residual risks below are non-blocking.

## Remediation verified against the code

1. `scripts/roleloader.mjs:821-846` (D1): no `.git` → `renameSync`; with `.git` → `git mv` with stderr captured (`stdio: ["ignore","ignore","pipe"]`); on failure → `renameSync`; if both fail the message carries git's stderr. Confirmed in `git show 9b21788 -- scripts/roleloader.mjs`.
2. `scripts/roleloader.mjs:948` (D2): the success hint lists six files — `roles/<new>` + ledger **and** `roles/<old>` + ledger — so the gated commit also deletes the old paths.
3. `server/worklogs.py:96-102` (D3): the ledger record is `{date, summary, files, commit_hash, run_id}` with no `role_id`, so a moved ledger needs no rewrite; the old D3 note about a `role_id` field no longer applies.
4. `tests/test_cli_rename.py` (D4): two tests drive the real node CLI against a temp server, including request/approve and cleanup (shutdown + `rmtree`).

## Suites (re-run)

1. `.venv\Scripts\python.exe -m pytest -q` → `258 passed, 1 warning in 132.99s` (only the Starlette/httpx deprecation warning).
2. `node --test` with `.osp/config.json` moved aside and restored → `tests 57, pass 57, fail 0, cancelled 0, skipped 0, todo 0, duration 4854.1631 ms`; `Test-Path` true, `hash_match=True` (SHA256 before/after).
3. `.venv\Scripts\python.exe -m pytest tests/test_cli_rename.py -q` → `2 passed in 24.14s`.
4. Independent CLI smoke (temp git project, port 6680, tracked package + ledger): `rename-role architect win --yes` exit 0, hint contains `roles/architect/role.toml` (true); request with the six files → id 1; `approve 1 --project <temp>` → `committed` (`b17288e "Migrate architect to win"`); `git ls-tree -r HEAD` = `.osp/roles/win/worklog.jsonl | README.md | roles/win/SKILL.md | roles/win/role.toml` (no `architect` paths); `git status` clean apart from untracked `.osp/migrations/`, `.osp/roles.db`, `server/`; backup `<stamp>-architect` present; lock absent; `/api/roles/win` 200, `/api/roles/architect` 404.

## Evidence per original defect

- **D1** (untracked `git mv` abort): `test_git_mv_falls_back_to_rename_for_untracked_package` — untracked package in a git repo, `rename-role` exit 0, package moved, `id = "win"`, 200/404. Code fallback above; the previous "Command failed: git mv …" abort is gone.
- **D2** (old paths left in HEAD): `test_rename_role_moves_files_and_commits_deletion` asserts the hint contains `roles/architect/role.toml`, commits `MIGRATION_FILES` (three new + three old paths), then `git ls-tree -r HEAD` has no `roles/architect/` or `.osp/roles/architect/` entries and `git status --porcelain` for both old paths is empty. Reproduced independently in step 4.
- **D3**: the test's `ORIGINAL_LEDGER` has no `role_id` and is compared byte-for-byte after the move (`ledger_new.read_text() == ORIGINAL_LEDGER`); the API work log still follows the id (`worklogs?role_id=win` → the pre-migration summary, architect → `[]`).
- **D4**: CLI file moves, ledger move, backup, refusals and the commit gate now run in pytest (`tests/test_cli_rename.py`, 344 lines), not only in manual evidence.

## Engineer's machine-mode resync-order note (unchanged)

The dry run still runs before any file move (`roleloader.mjs:876-885`), which machine mode requires because a project's first API call syncs its roles once (`server/app.py:152-163`); legacy mode syncs at startup (`server/app.py:105`). The dry-run counts (`menu 2, worklogs 1`) prove the old package is indexed when the plan is computed.

## Residual risks (non-blocking)

- Rollback restores the worktree only (`restoreFromBackup`, `roleloader.mjs:848-857`, no index reset): after a successful `git mv` plus a failed API call the index keeps the staged rename while the files are back, so the next gate's status snapshot sees a dirty tree; recovery is manual (re-add or reset the old paths).
- A failed apply leaves `.osp/migrations/<stamp>-<old>/` and a stray `.osp/roles/<old>/worklog.lock`; a stale `.osp/roles.migration.lock` blocks later attempts until removed.
- No alias table: any external link to the old id breaks by design.
- The ledger is role-agnostic now, but lines written by older builds may still contain `role_id`; nothing imports ledgers back into the DB today, so there is no resurrection path.
- Setup still requires the server to index the same roles dir as `--project`: in legacy single-root mode a foreign `--project <dir>` returns `409 ROLE_MIGRATION_SCOPE` (use machine mode or run the server from that project).
