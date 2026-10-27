---
名称: roleloader
描述: Load or create OSP roles from the roles/ packages and start/stop the local role server (port 6666). Use when a workflow needs one or more role bundles (profile + SKILL.md + recent work logs + ADRs + project context) or when a new role should be scaffolded.
---

Perform the following:

1. **Server first**: run `node scripts/roleloader.mjs status`. If it is not running, run `node scripts/roleloader.mjs serve` (writes `.osp/role-server.pid`, waits for health on `http://127.0.0.1:6666`). `OSP_ROLE_PORT` overrides the port; `OSP_ROLE_DB` overrides the database path.
2. **Sync packages**: `node scripts/roleloader.mjs sync` — scans `roles/*/role.toml`, validates each package, upserts changed rows, and prints `N roles, E errors`. A bad package is reported and isolated; it never blocks the others.
3. **Pick the roles** for the task:
   - `node scripts/roleloader.mjs list` — show id, name, title, icon, menu count.
   - `node scripts/roleloader.mjs load <role-id> --json` — the full activation bundle as JSON (profile, `SKILL.md`, 5 latest work logs, 5 latest ADRs, project-context excerpt).
   - `node scripts/roleloader.mjs load <role-id> --prompt` — the same bundle rendered as one prompt block, ready to hand to a sub-agent.
   - Repeat `load` once per role; one role = one sub-agent.
4. **Create a role when none fits**: `node scripts/roleloader.mjs new <role-id> --name "<Name>" --title "<Title>" --icon "<emoji>"`. It writes `roles/<role-id>/role.toml` + an empty `SKILL.md` and refuses a duplicate id or a bad slug. Fill the persona, menu, and activation fields by editing the files, then run `sync` again.
5. **Stop when done**: `node scripts/roleloader.mjs stop` (or `POST /api/shutdown`). Both set the uvicorn `should_exit` flag, wait for the process to exit, and remove the PID file.

Rules:

- Role definitions stay files (`roles/<id>/role.toml` + `SKILL.md`); the database is a rebuildable index. Never hand-edit `.osp/roles.db`.
- Read only the roles the task actually needs, one at a time — never eagerly load the whole catalogue into a prompt.
- Report the exact command output to the user (added/updated counts, errors, the loaded role ids).
