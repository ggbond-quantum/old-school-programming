---
name: roleloader
description: 'Load or create OSP roles from the roles/ packages, drive the local role server (one instance, many projects; `--project` selects one), and run the workflow commit gate (request / approve / log). Use when a workflow needs one or more role bundles, a new role, a project selection, or the commit + work-log protocol.'
---

# Roleloader

In an installed environment (M6), `osp` wraps these verbs: `osp roles ...` and the `board`, `board-add`, `board-move`, `request`, `requests`, `approve`, `reject`, and `log` subcommands forward to the bundled `roleloader.mjs`, and `osp role-rename <old> <new>` forwards to `rename-role`. In a repo checkout the commands below are the canonical contract; both paths share the same project and runtime resolution.

Perform the following:

1. **Resolve the project, then the server**: the project comes from `--project <id|path>`, then `OSP_PROJECT`, then `./.osp/config.json`, then dev-mode `cwd`. The runtime is resolved in this order: `.osp/config.json` `runtime_dir` → `OSP_RUNTIME_DIR` → an installed `osp` shim on `PATH` → dev-mode `cwd`. Every runtime candidate is validated by `server/__main__.py` plus a `.venv` interpreter (`Scripts/python.exe` or `bin/python`); a runtime found through the `osp` shim uses that runtime's `runtime.json` port. In an installed environment prefer `osp status` / `osp serve --foreground --data <project>`; in a repo checkout run `node scripts/roleloader.mjs status [--project <id>]` and `node scripts/roleloader.mjs serve [--foreground] [--project <id>]`. `--foreground` keeps the server in the current terminal (stdio inherited, no detach) and waits for it to exit; use it on sandboxed hosts that reclaim a detached child once the launching command returns, and keep that terminal open. If it is not running, `serve` starts the runtime's venv `python -m server` (cwd = runtime, `OSP_RUNTIME_DIR`/`OSP_PROJECT` set) and reuses a healthy instance; dev mode keeps `.osp/role-server.pid` and waits for health on `http://127.0.0.1:6677`. When no runtime and no `cwd/server` resolve, `serve` exits 1 quickly and prints the `osp install <cwd>` / `osp serve --data <cwd>` remedy instead of writing a pid file. `OSP_ROLE_PORT` overrides the port only in dev mode; `OSP_ROLE_DB` still overrides the database path. `status` prints the runtime directory, port, and project count. Projects are inventoried through `GET /api/projects`; `POST` registers one and `DELETE` unregisters it without touching project data.
2. **Sync packages**: `node scripts/roleloader.mjs sync [--project <id>]` — scans the selected project's `roles/*/role.toml`, validates each package, upserts changed rows, and prints `N roles, E errors`. A bad package is reported and isolated; it never blocks the others.
3. **Pick the roles** for the task:
   - `node scripts/roleloader.mjs list` — show id, name, title, icon, menu count.
   - `node scripts/roleloader.mjs load <role-id> --json` — the full activation bundle as JSON (profile, `SKILL.md`, 5 latest work logs, 5 latest ADRs, project-context excerpt).
   - `node scripts/roleloader.mjs load <role-id> --prompt` — the same bundle rendered as one prompt block, ready to hand to a sub-agent.
   - Repeat `load` once per role; each bundle is a blueprint for the host that executes the work.
4. **Read and move the kanban** (`.osp/kanban.md` stays canonical; mutations are not auto-committed). `board*` is a local file operation: the CLI shells out to `python scripts/osp_board.py` with `TRAE_PROJECT_DIR=<project root>`, so no server is required:
   - `node scripts/roleloader.mjs board [--json]` — rows plus one count per status from the board file; a missing file is an empty board.
   - `node scripts/roleloader.mjs board-add "task" [--spec docs/specs/<file>.md]` — append a backlog row with an auto id; an empty task is refused.
   - `node scripts/roleloader.mjs board-move <id> <status>` — move a row to backlog/doing/blocked/done. A refused move (bad status, unknown id, or a gated done move) prints the reason, including the missing Spec criteria, and exits 1; the file is unchanged.
5. **Create a role when none fits**: `node scripts/roleloader.mjs new <role-id> --name "<Name>" --title "<Title>" --icon "<emoji>" [--project <id>]`. It writes the selected project's `roles/<role-id>/role.toml` + an empty `SKILL.md` and refuses a duplicate id or a bad slug. Fill the persona, menu, and activation fields by editing the files, then run `sync` again.

5a. **Role lifecycle — display name vs id**:
   - `[role].id` and the folder `roles/<id>/` are immutable by hand; the folder name must equal the id. A supported id change goes only through the explicit migration in step 5b.
   - **Display rename** (Winston → Win): edit `[role].name` (optionally `title`, `icon`, persona fields), keep the id, then `osp sync` (installed) or `node scripts/roleloader.mjs sync` (repo checkout); verify with `osp load <id> --json` or `node scripts/roleloader.mjs load <id> --json`. Work logs stay attached by `role_id`, render the current name, and are never migrated for a display rename.
   - **New role:** `osp new <id> ...` or `node scripts/roleloader.mjs new ...`, fill the package, then `sync`. It starts with zero work logs and inherits nothing from another role.
   - **Delete+create is not a rename:** removing a package makes `sync` mark the row `active = 0`; its logs remain queryable by the old id, but the role disappears from the list and activation endpoint. Retire roles this way, never rename this way.
   - **Id change is a separate, explicit migration.** A deliberate id change (rare) uses `osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]` (installed) or `node scripts/roleloader.mjs rename-role <old-id> <new-id> ...` (repo checkout). It is not a display rename and never runs implicitly; see step 5b. Never edit the id or folder by hand.

5b. **Role-id migration (explicit, project roles only)**:
   - Commands: `osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]` or `node scripts/roleloader.mjs rename-role <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]`.
   - `--dry-run` prints the plan and per-table counts (`menu`, `worklogs`, `commit_requests`) and changes nothing. A real run requires `--yes`.
   - CLI: backs up `roles/<old>` and `.osp/roles/<old>` under `.osp/migrations/<timestamp>-<old>/`, takes `.osp/roles.migration.lock`, `git mv` (or renames) the package and the JSONL ledger, rewrites `[role].id` and the `SKILL.md` references, then calls `POST /api/roles/{old}/rename`. If the call fails it restores the files; a failed transaction leaves the database untouched.
   - Server: one transaction inserts the new role, moves `role_menu`/`worklogs`/`commit_requests`, deletes the old row, and records a `role_events` `id_rename` row. `workflow_runs` is frozen history and is no longer touched.
   - Scope and refusals: project roles only (runtime/default roles → 409). Invalid or same id → 400, unknown old id → 404, existing target → 409. No aliases: the old id returns 404, and historical work logs show the new id.
   - The migration does not commit. Submit the moved files through the normal gate with the new role id: `request --role <new-id> --files "roles/<new>/role.toml,roles/<new>/SKILL.md,.osp/roles/<new>/worklog.jsonl" ...`, then `approve`.

6. **Run the commit-gate workflow**:
   - `request --role dev --session "<session>" --task "<slice>" --message "<subject>" --files "a,b" --evidence "<test output>"` → prints the pending request; keep its `id`. `--session` is free-form (the active Spec path or `task:<slug>`) and groups requests and logs without a run lifecycle.
   - `requests --status pending [--role dev] [--session "<session>"]` → JSON list of requests to review.
   - `approve <request-id> --note "<why>"` → the server re-checks the tree, commits exactly the listed files, and returns the commit hash.
   - `reject <request-id> --note "<findings>"` → marks the request rejected; no git action.
   - `log --role dev --session "<session>" --summary "<what changed>" --files "a,b" --commit <hash>` → writes the DB row and appends `.osp/roles/<id>/worklog.jsonl`.
7. **Ask before stopping the server**: `stop` (`osp stop` installed, `node scripts/roleloader.mjs stop` in a repo checkout) sets the uvicorn `should_exit` flag, waits for the process to exit, and removes the PID file. Ask the user for consent before running it, and note that one machine server is shared by every registered project, so stopping it ends every project's session; if the user declines, leave it running and tell them how to stop it later.

Rules:

- Role definitions stay files (`roles/<id>/role.toml` + `SKILL.md`); the database is a rebuildable index. Never hand-edit `.osp/roles.db`.
- Machine mode: one instance and one port serve every project. Pass `--project <id>` (or set `OSP_PROJECT`) when the cwd is not the project, and never start a second server for another project. `sync`, `board`, `request`, `log`, `new`, and `rename-role` act on the selected project, and every API call carries `?project=<id>`.
- Never copy `.osp/roles.db` between projects: it is a per-project index, rebuilt by `sync` from that project's `roles/`.
- Read only the roles the task actually needs, one at a time — never eagerly load the whole catalogue into a prompt.
- Sub-agents never run git; only `approve` commits, and only the listed files. Never `push`, `reset`, `checkout`, or `--no-verify`.
- Report the exact command output to the user (added/updated counts, errors, the loaded role ids, request ids, commit hashes).
