---
名称: roleloader
描述: Load or create OSP roles from the roles/ packages, drive the local role server (port 6677), and run the workflow commit gate (run / request / approve / log). Use when a workflow needs one or more role bundles, a new role, or the commit + work-log protocol.
---

Perform the following:

1. **Server first**: run `node scripts/roleloader.mjs status`. If it is not running, run `node scripts/roleloader.mjs serve` (writes `.osp/role-server.pid`, waits for health on `http://127.0.0.1:6677`). `OSP_ROLE_PORT` overrides the port; `OSP_ROLE_DB` overrides the database path.
2. **Sync packages**: `node scripts/roleloader.mjs sync` — scans `roles/*/role.toml`, validates each package, upserts changed rows, and prints `N roles, E errors`. A bad package is reported and isolated; it never blocks the others.
3. **Pick the roles** for the task:
   - `node scripts/roleloader.mjs list` — show id, name, title, icon, menu count.
   - `node scripts/roleloader.mjs load <role-id> --json` — the full activation bundle as JSON (profile, `SKILL.md`, 5 latest work logs, 5 latest ADRs, project-context excerpt).
   - `node scripts/roleloader.mjs load <role-id> --prompt` — the same bundle rendered as one prompt block, ready to hand to a sub-agent.
   - Repeat `load` once per role; one role = one sub-agent.
4. **Read and move the kanban** (`.osp/kanban.md` stays canonical; mutations are not auto-committed):
   - `node scripts/roleloader.mjs board [--json]` — rows plus one count per status from the board file; a missing file is an empty board.
   - `node scripts/roleloader.mjs board-add "task" [--spec docs/specs/<file>.md]` — append a backlog row with an auto id; an empty task is refused.
   - `node scripts/roleloader.mjs board-move <id> <status>` — move a row to backlog/doing/blocked/done. A refused move (bad status, unknown id, or a gated done move) prints the reason, including the missing Spec criteria, and exits 1; the file is unchanged.
5. **Create a role when none fits**: `node scripts/roleloader.mjs new <role-id> --name "<Name>" --title "<Title>" --icon "<emoji>"`. It writes `roles/<role-id>/role.toml` + an empty `SKILL.md` and refuses a duplicate id or a bad slug. Fill the persona, menu, and activation fields by editing the files, then run `sync` again.
6. **Run the commit-gate workflow**:
   - `run-start --task "<task>" --roles dev,engineer [--server-started]` → prints the run JSON; keep `id` as `run_id`.
   - `request --role dev --run <run_id> --task "<slice>" --message "<subject>" --files "a,b" --evidence "<test output>"` → prints the pending request; keep its `id`.
   - `requests --status pending [--role dev]` → JSON list of requests to review.
   - `approve <request-id> --note "<why>"` → the server re-checks the tree, commits exactly the listed files, and returns the commit hash.
   - `reject <request-id> --note "<findings>"` → marks the request rejected; no git action.
   - `log --role dev --run <run_id> --summary "<what changed>" --files "a,b" --commit <hash>` → writes the DB row and appends `.osp/roles/<id>/worklog.jsonl`.
   - `run-close <run_id> --status completed|failed|blocked` → stores `ended_at` and the terminal status.
7. **Stop when done**: `node scripts/roleloader.mjs stop` (or `POST /api/shutdown`). Both set the uvicorn `should_exit` flag, wait for the process to exit, and remove the PID file.

Rules:

- Role definitions stay files (`roles/<id>/role.toml` + `SKILL.md`); the database is a rebuildable index. Never hand-edit `.osp/roles.db`.
- Read only the roles the task actually needs, one at a time — never eagerly load the whole catalogue into a prompt.
- Sub-agents never run git; only `approve` commits, and only the listed files. Never `push`, `reset`, `checkout`, or `--no-verify`.
- Report the exact command output to the user (added/updated counts, errors, the loaded role ids, request ids, commit hashes).
