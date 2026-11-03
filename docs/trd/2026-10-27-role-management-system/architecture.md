# Architecture — OSP role management system

## Tech choices

| Layer | Choice | Why |
|---|---|---|
| Runtime | Python 3.12.12 + uv 0.12.17 | Already installed; `uv run` gives a reproducible env without a manual venv |
| API | FastAPI + uvicorn | Small typed HTTP layer; auto docs; no ORM needed |
| Storage | stdlib `sqlite3` (WAL, foreign keys) | Zero extra dependency; one file; easy to rebuild |
| TOML | stdlib `tomllib` | Role packages are TOML; no parser dependency |
| Console | TypeScript compiled by `tsc`, plain DOM + Canvas 2D | Uses TypeScript without a framework or runtime bundle |
| CLI | Node.js 24, ESM, built-in modules only (`node:http`) | `roleloader` needs fs/readline/http/child_process, nothing else; `node:http` is used for localhost calls because global `fetch` does not reach loopback in the sandbox |
| Tests | pytest + httpx (Python), `node:test` (CLI) | Real HTTP and real temp-git evidence |

Decision records: [ADR 2026-10-27-role-system-database-and-server](../../adr/2026-10-27-role-system-database-and-server.md), which supersedes the file-only decision in ADR 2026-10-22; [ADR 2026-10-28-machine-runtime-multi-project](../../adr/2026-10-28-machine-runtime-multi-project.md), which adds the machine runtime and the multi-project registry; and [ADR 2026-10-28-windows-installer-and-osp-cli](../../adr/2026-10-28-windows-installer-and-osp-cli.md), which adds the per-user offline installer and the `osp` CLI.

## Role package schema

Every role is `roles/<role-id>/` with exactly two authored files plus an append-only ledger:

```toml
# roles/architect/role.toml
[role]
id = "architect"
name = "Winston"
title = "System Architect"
icon = "🏗️"
role = "Convert the PRD and UX into technical architecture decisions..."
identity = "Channels Martin Fowler's pragmatism and Werner Vogels's cloud-scale realism."
communication_style = "Calm and pragmatic. Answers with trade-offs, not verdicts."
principles = ["Rule of Three before abstraction.", "Boring technology for stability."]

[activation]
prepend = []
append = []
persistent_facts = []

[[menu]]
code = "CA"
description = "Produce the architecture spine"
skill = "osp-architecture"   # or prompt = "..."
```

Migration mapping from BMAD: `[agent]` → `[role]`; `[[agent.menu]]` → `[[menu]]`; `activation_steps_prepend/append` and `persistent_facts` → `[activation]`; a migrated tool becomes a local skill under `skills/osp-*/`, referenced as `skill = "osp-<name>"`.

- `SKILL.md` keeps the persona, activation order, and menu behavior, but replaces `_bmad/scripts/resolve_*.py` calls with the roleloader activation bundle.
- `worklog.jsonl` is append-only, one JSON object per line: `{"date","summary","files","commit_hash","run_id"}`.
- `skills/osp-<name>/SKILL.md` holds the 19 ported workflow skills (14 role workflows + 5 shared tools); they are not listed as roles.

## Module map

| Path | Responsibility |
|---|---|
| `roles/<id>/role.toml`, `SKILL.md` | Canonical role definitions (committed) |
| `skills/osp-*/SKILL.md` | 19 ported workflow skills (committed) |
| `server/__main__.py` | Process entry: uvicorn Server with `should_exit` access |
| `server/app.py` | FastAPI app, route registration, static console mount at `/` |
| `server/config.py` | Runtime and project config: `runtime.json` + `projects.json` load/save (atomic write) and runtime-dir resolution |
| `server/projects.py` | Project registry: id slug + collision suffix, per-project DB and roles paths, connection cache closed at shutdown |
| `server/db.py` | Connection, schema init, idempotent migrations |
| `server/roles.py` | TOML validation, sync, profile, activation bundle, id migration (`rename_role`) |
| `server/worklogs.py` | DB rows + JSONL append, list, work-log payload |
| `server/commits.py` | Request/review/approve/reject, git snapshot comparison, commit |
| `server/modules.py` | osp_graph reuse, snapshot insertion, latest snapshot read |
| `server/runs.py` | Workflow run lifecycle |
| `server/board.py` | Board read/add/move over `.osp/kanban.md`, reusing `scripts.osp_board` parse/render and the done-gate; markdown stays canonical |
| `console/index.html`, `console/build.mjs` | Console shell, tsc + asset build |
| `console/src/*.ts` | API client, views, constellation, module graph |
| `console/src/styles.css` | Dark console theme (copied into dist by the build) |
| `console/dist/*` | tsc output and copied assets served by FastAPI |
| `cli/osp.py` | Umbrella CLI: native `install`/`version`/`serve`/`status`/`stop`/`projects`, plus delegation of role (including `role-rename`), board, run, request, and log verbs to the bundled `roleloader.mjs`; stdlib JSON/HTTP only |
| `scripts/roleloader.mjs` | CLI verbs: list/sync/load/new/rename-role/serve/stop/status, plus `--project` resolution and machine-mode `serve`/`status` |
| `scripts/osp_install.py` | Stdlib installer: runtime copy, venv, optional project plugin copy (the `osp install` path passes `plugin=False`), hooks merge with backup (only when the plugin is copied), roles seed, config, `.gitignore` block, registry write, manifest |
| `scripts/osp_setup.py` | Installer core: payload copy, uv venv from the bundled Python, vendor package copy, shims, HKCU PATH merge/remove, uninstall key, silent mode |
| `scripts/osp_setup_gui.py` | tkinter wizard: directory chooser, options, progress, and uninstall entry; calls `scripts/osp_setup.py` |
| `scripts/build_installer.py` | Build orchestrator: stage `build/payload`, bundle Python/uv/Node/vendor packages, PyInstaller one-file, `--skip-download`, `--no-exe`, silent self-test |
| `scripts/__init__.py` | Lets the server import `scripts.osp_graph` cleanly |
| `commands/roleloader.md` | Slash-command wrapper (canonical + `.trae` copy) |
| `tests/test_*.py`, `tests/*.test.mjs` | API, commit gate, module, CLI tests |

## Runtime and project layout

One machine-level runtime serves many projects (ADR 2026-10-28-machine-runtime-multi-project). The runtime holds code and the Python environment; every project holds its own data, roles, board, and docs, all committed.

```
<runtime-dir>/                     # default %LOCALAPPDATA%\osp / ~/.local/share/osp; --runtime-dir overrides
├── server/                        # server code
├── console/dist/                  # built console
├── roles/                         # default role seed
├── templates/                     # doc templates
├── scripts/                       # runtime-side scripts
├── .venv/                         # fastapi + uvicorn
├── runtime.json                   # {version, port, python} — the only port authority
└── projects.json                  # {version, projects:[{id, name, root, added_at}]}

<project>/
├── scripts/                       # thin copy: osp_hook.py + roleloader.mjs
├── roles/                         # role packages (seeded by the installer, then reviewable and editable)
├── .osp/config.json               # {project_id, runtime_dir}
├── .osp/roles.db                  # per-project SQLite (rebuildable index + operational record)
├── .osp/roles/<id>/worklog.jsonl  # append-only ledger
├── .osp/migrations/<timestamp>-<id>/  # role-id migration backup (package + ledger)
├── .osp/roles.migration.lock      # exclusive lock held during an id migration
├── .osp/kanban.md                 # committed board
├── .osp/install.json              # installer manifest: files, runtime version, host
└── docs/                          # durable docs
```

- `runtime.json` is the only port authority; `.osp/config.json` stores `project_id` and `runtime_dir`, never a port.
- The project's `.trae/` plugin (commands, roles, skills, rules, templates, scripts, `hooks.json`) is installed separately by the Trae channel; `osp install` never copies it and never merges `hooks.json`.
- Project ids are directory-name slugs; collisions append `-2`, `-3`; no hashing.
- Deleting `.osp/roles.db` and running `roleloader sync` rebuilds that project's index from `roles/`.
- A repo without `.osp/config.json` (this one) runs in dev mode from `cwd` through `create_app(root=...)`.

## Windows installer and `osp` CLI (M6)

M5 still assumes a checkout plus Python, Node, and uv. M6 packages the machine runtime for people who have none of them (ADR [2026-10-28-windows-installer-and-osp-cli](../../adr/2026-10-28-windows-installer-and-osp-cli.md)).

- **Artifact:** `python scripts/build_installer.py` produces `build/osp-setup.exe`, a PyInstaller one-file `--windowed` executable whose tkinter wizard asks for the install directory. No Inno Setup, NSIS, or MSI/WiX. `build/` is gitignored and nothing under it is committed.
- **Per-user:** the installer writes only under the chosen directory and `HKCU`; no admin, no HKLM. Default `%LOCALAPPDATA%\Programs\OSP`.
- **Install directory = machine runtime:** M5's `--runtime-dir` resolves to the same directory; `runtime.json` stays the only port authority and `projects.json` the registry.
- **Offline payload:** bundled Python 3.12 (uv-managed), `uv.exe`, portable `node.exe` plus licenses, vendored `fastapi`/`uvicorn`, and the repo assets. The installer runs `uv venv --clear --python <bundled python>`, copies the vendored packages into `.venv/Lib/site-packages`, and performs **no network access**; only the build may download, once, with `--skip-download` reusing the cache.
- **Reinstall/recovery:** before mutation, back up the complete existing installation into a same-parent `.osp-install-*` workspace. Remove only managed assets and copy the new payload inside the existing root—never rename or atomically replace that root—then run `uv venv --clear` against the real root and refresh vendored packages, shims, fallbacks, and runtime metadata. Restore the complete backup on failure and remove the workspace after success or successful recovery; preserve `projects.json`, non-managed data, and the existing port unless explicitly replaced.

```
<install>/                  # default %LOCALAPPDATA%\Programs\OSP; chosen in the wizard
├── server/ console/dist/ roles/ templates/ scripts/
├── .venv/                 # created by uv from the bundled Python, offline
├── runtime.json projects.json
├── payload/               # bundled python, vendor site-packages, uv.exe, node.exe, licenses/
├── cli/osp.py             # umbrella CLI
├── bin/osp.cmd python.cmd node.exe uv.exe
└── uninstall.exe          # or osp-setup.exe --uninstall
```

- **PATH:** `<install>\bin` is appended to `HKCU\Environment\Path` exactly once (case-insensitive compare, after existing entries); `--no-path` skips the edit; uninstall removes exactly that entry.
- **Shims:** `bin\osp.cmd` locates `<install>` from its own path and runs `<install>\.venv\Scripts\python.exe <install>\cli\osp.py`, so `osp status` works from any cwd; `bin\python.cmd` forwards to the bundled Python for project hooks; `bin\node.exe` runs the bundled `roleloader.mjs`; `bin\uv.exe` is the bundled uv. System Python/Node installs are never edited.
- **Uninstall:** removes the install tree, the PATH entry, and the `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\OSP` key; project `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/` stay.

**CLI contract.** `osp` is one command; `roleloader.mjs` and `osp_board.py` stay the internal implementations.

| Command | Effect |
|---|---|
| `osp install <project>` | Wire data, config, and thin scripts only (thin `scripts/`, roles seed, `.osp/config.json`, marked `.gitignore` block, `.osp/install.json`, registry) and register it with the machine server; no `.trae/` copy and no `hooks.json` merge — the Trae plugin installs separately |
| `osp version` | Print exactly `OSP 0.2.0` from the shipped version metadata without contacting the role server; no `osp --version` alias |
| `osp serve [--data <dir>] [--port N]` | Start `<install>/.venv` `python -m server` with `cwd=<install>` (`OSP_RUNTIME_DIR`); `--data` registers that project and sets `OSP_PROJECT` as the default data root; reuse a healthy instance |
| `osp status` | Print the runtime directory, port, and project count; works from any cwd |
| `osp stop` | `POST /api/shutdown`, wait for exit, remove the PID file |
| `osp projects` | List the registry, including `missing` roots |
| `osp roles ...` | Forward `list`/`sync`/`load`/`new` to the bundled `roleloader.mjs` |
| `osp role-rename <old> <new> [--project <id\|path>] [--dry-run] [--yes]` | Forward to `roleloader rename-role`: back up the package + ledger, move them, rewrite `[role].id`/`SKILL.md`, call the rename API, roll files back on failure; the commit stays in the normal gate |
| `osp board`, `osp board-add`, `osp board-move` | Forward to the roleloader board verbs; `.osp/kanban.md` stays canonical |
| `osp run-start`, `osp run-close`, `osp request`, `osp requests`, `osp approve`, `osp reject`, `osp log` | Forward to the roleloader commit-gate verbs |

**Build pipeline.** `scripts/build_installer.py` (standard library):

1. Stage `build/payload/` from the repo assets (`server/`, `console/dist/`, `roles/`, `templates/`, `scripts/`, `cli/osp.py`) plus the bundled Python, `uv.exe`, `node.exe` + license, and the vendored packages installed with uv into a staging directory.
2. Create a build venv, `uv pip install` PyInstaller, and run PyInstaller one-file `--windowed` with the staged payload added; output `build/osp-setup.exe`.
3. Flags: `--skip-download` (reuse cached downloads), `--no-exe` (stage only), and the headless test mode `--silent --dir <tmp> --no-path`.
4. `build/` is added to `.gitignore`; the exe, payload, and PyInstaller work directories are never committed.

## Data model

```mermaid
erDiagram
  roles ||--o{ role_menu : has
  roles ||--o{ worklogs : writes
  roles ||--o{ commit_requests : submits
  workflow_runs ||--o{ worklogs : groups
  workflow_runs ||--o{ commit_requests : groups
  workflow_runs ||--o{ role_events : records
  graph_snapshots ||--o{ modules : contains
  graph_snapshots ||--o{ module_edges : contains
```

- `roles(id PK, name, title, icon, role, identity, communication_style, principles JSON, activation_prepend JSON, activation_append JSON, persistent_facts JSON, source_path, updated_at)`
- `role_menu(role_id, code, description, skill, prompt, capability, sort_order)` — exactly one of skill/prompt/capability is non-null.
- `worklogs(id PK, role_id FK, date, summary, files JSON, commit_hash, run_id FK, created_at)`
- `workflow_runs(id PK, task, roles JSON, started_at, ended_at, server_started, status)`
- `commit_requests(id PK, run_id FK, role_id FK, task, message, files JSON, diff_summary, evidence JSON, status_snapshot, content_snapshot, status, decision_note, commit_hash, created_at, decided_at)`
- `role_events(id PK, event CHECK(id_rename\|merge), old_id, new_id, at, run_id FK)` — one `id_rename` row per applied role-id migration; the old/new ids are text, not foreign keys, because the old row is deleted.
- `graph_snapshots(id PK, generated_at, source, node_count, edge_count, isolated_count, receipt)`
- `modules(snapshot_id FK, module, purpose, community, rank, degree, isolated, path)`
- `module_edges(snapshot_id FK, source, target)`
- `worklog.jsonl` mirrors `worklogs` for durability; the DB is rebuildable, the JSONL is the committed ledger.

## API surface

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Built console from `<runtime>/console/dist` in machine mode, `root/console/dist` in dev mode |
| GET | `/api/health` | `{status:"ok", version, db}`; machine mode adds the project count and `runtime_dir` |
| GET | `/api/projects` | Registry list: `id`, `name`, `root`, `added_at`, plus `missing` when the project root is gone |
| POST | `/api/projects` | Register `{root, name}`: generate the id, initialise the project DB, sync its roles |
| DELETE | `/api/projects/{id}` | Unregister only; project files and data stay on disk |
| GET | `/api/roles` | List profiles and menu counts |
| GET | `/api/roles/{id}` | Profile + menu |
| GET | `/api/roles/{id}/activation` | Profile, SKILL.md, 5 latest logs, 5 latest ADRs, context excerpt |
| POST | `/api/roles/sync` | Scan `roles/*/role.toml`, upsert, report added/updated/errors |
| POST | `/api/roles/{old_id}/rename` | Body `{new_id, dry_run}`: one transaction moves menus, work logs, commit requests, and `workflow_runs.roles`, deletes the old row, records `role_events` `id_rename`; dry run only counts. 400 invalid/same, 404 unknown old, 409 target exists or runtime role |
| GET | `/api/worklogs` | Filter by role, search, limit/offset |
| POST | `/api/worklogs` | Append DB row + JSONL |
| POST | `/api/commits/requests` | Create a pending commit request |
| GET | `/api/commits/requests` | List, filter by status/role |
| GET | `/api/commits/requests/{id}` | Request + stored git snapshots |
| POST | `/api/commits/requests/{id}/approve` | Re-check tree, commit listed files, store hash |
| POST | `/api/commits/requests/{id}/reject` | Store reason, no git action |
| POST | `/api/modules/refresh` | Run osp_graph analysis, store a snapshot |
| GET | `/api/modules` | Latest snapshot with nodes and edges |
| POST | `/api/runs` / `GET /api/runs` / `POST /api/runs/{id}/close` | Workflow run lifecycle |
| GET | `/api/board` | Board rows from `.osp/kanban.md` plus one count per status; missing file → empty board |
| POST | `/api/board/tasks` | Append a backlog row (auto id, optional spec); empty task → 400 |
| POST | `/api/board/tasks/{id}/move` | Move a row; bad status 400, unknown id 404, gated done move 409 with the missing Spec criteria |
| POST | `/api/shutdown` | Set `uvicorn_server.should_exit = True` |

Every business route below `/api/` accepts `?project=<id>`. A missing parameter resolves in order: `OSP_PROJECT` → the sole registered project → 400 `PROJECT_REQUIRED`. Dev mode has one root and ignores the parameter. `/api/projects`, `/api/health`, and `/api/shutdown` are runtime-wide.

The console builds the constellation client-side from `/api/worklogs` plus `/api/roles`; no graph endpoint is needed.

## Key flows

**Install and register:** `python scripts/osp_install.py --target <project> --runtime-dir <dir>` → validate both directories → copy `server/`, `console/dist/`, `templates/`, the default `roles/`, and runtime `scripts/` into the runtime and write `runtime.json` → create `.venv` (uv when available, otherwise `venv` + pip; `--no-venv` skips) → copy `.trae/` and the thin `scripts/`, merge `hooks.json` (existing file backed up to `hooks.json.bak-<timestamp>`, deduped by `osp_hook.py`), seed `roles/` only when missing, write `.osp/config.json`, append the marked `.gitignore` block, and write the manifest → start or reuse the server → `POST /api/projects` → read `GET /api/projects` back. `osp install` performs the same project wiring through `plugin=False`: no `.trae/` copy and no `hooks.json` merge. `--dry-run` prints the plan; `--upgrade` refuses to overwrite locally modified files unless `--force`; `--uninstall-project` removes installed files and keeps data.

**Install from the exe (M6):** double-click `osp-setup.exe` → the tkinter wizard validates the chosen directory (default `%LOCALAPPDATA%\Programs\OSP`) → copy `payload/` → `uv venv --python <bundled python>` → copy the vendored packages → write `runtime.json` and an empty `projects.json` → write `bin\osp.cmd`, `bin\python.cmd`, `bin\node.exe`, `bin\uv.exe` → append `<install>\bin` to `HKCU\Environment\Path` once and write the HKCU uninstall key. Then `osp install <project>` wires the project's data, config, and thin scripts (no plugin), `osp serve` starts the machine server, `osp status` reports the runtime directory, port, and project count from any cwd, and the console selector lists the project. Uninstall removes the install tree, the PATH entry, and the uninstall key, keeping project data. `--no-path` and `--silent --dir <tmp> --no-path` exist for conservative installs and tests.

**Build the installer:** `python scripts/build_installer.py` stages `build/payload/` and emits `build/osp-setup.exe`; `--skip-download` reuses cached downloads and `--no-exe` stages only. A staged fallback (`build/payload/` + `osp-setup.cmd`) covers AV-blocked machines.

**Serve and switch projects:** `roleloader` resolves the project (`--project <id|path>` → `OSP_PROJECT` → `./.osp/config.json` → dev-mode `cwd`) and the runtime (the project config `runtime_dir` → `OSP_RUNTIME_DIR` → dev-mode `cwd`). In machine mode `serve` starts `<runtime>/.venv` `python -m server` with `cwd=<runtime>` and `OSP_RUNTIME_DIR`/`OSP_PROJECT` set, waits for health, and reuses a healthy instance; `status` prints the runtime directory, the port, and the project count. Every route resolves its project from `?project`, so the console switches projects without restarting the server. `sync` indexes the selected project's `roles/`.

**Sync:** `roleloader sync` → `POST /api/roles/sync` → `tomllib` parse each `role.toml` → validate required keys → upsert role and replace its menu rows in one transaction per role → return `{added, updated, errors}`. A bad package does not abort the others.

**Activation:** `roleloader load architect --prompt` → `GET /api/roles/architect/activation` → profile + SKILL.md + latest 5 logs + latest 5 ADRs + `.osp/context` excerpt → CLI renders one prompt block per role.

**Role-id migration:** `roleloader rename-role architect win [--dry-run] [--yes]` (or `osp role-rename ...`) → resolve the project and take `.osp/roles.migration.lock` → back up `roles/architect` and `.osp/roles/architect` to `.osp/migrations/<timestamp>-architect/` → `git mv` (or rename) the package and ledger → rewrite `[role].id` and the `SKILL.md` references → `POST /api/roles/architect/rename` with `{new_id, dry_run}`. The server validates scope (project roles only; runtime roles are 409) and refusals (400 invalid/same, 404 unknown, 409 target exists), then in one transaction inserts the new role, moves `role_menu`/`worklogs`/`commit_requests`, rewrites `workflow_runs.roles`, deletes the old row, and inserts the `role_events` `id_rename` row. A dry run returns the same counts without opening the transaction. If the API call fails, the CLI restores the backup; if it succeeds, the migration is authoritative and the files still need the normal `request`/`approve` commit. There is no alias: the old id returns 404 and historical logs resolve as the new id. Display renames never take this path.

**Commit gate:** sub-agent → `POST /api/commits/requests` with files, message, diff summary, evidence → server stores `git status --porcelain -- <files>` plus a **content snapshot** (size + first 4000 bytes of each listed file, or `{"missing": true}`) → main agent reviews → `POST .../approve` → server recomputes both snapshots; mismatch → 409 `TREE_CHANGED`; match → `git add -- <files>` + `git commit -m <message> -- <files>` + `git rev-parse HEAD` → store hash → sub-agent writes the work log with that hash. The content snapshot replaced `git diff --stat` because stat cannot tell two same-size edits apart and omits untracked files. Never `git push`, `reset`, `checkout`, or `--no-verify`.

**Module refresh:** `POST /api/modules/refresh` → `scripts.osp_graph.extract_imports(root)` → `louvain(edges)` → `pagerank(edges)` → `split_nodes` → insert snapshot, modules, edges in one transaction → `GET /api/modules` returns the latest snapshot. Isolated modules are stored with `isolated=1` and excluded from clusters.

**Board:** each request re-reads `.osp/kanban.md` through `scripts.osp_board.parse_kanban` and returns rows plus one count per status; a missing file serves an empty board, not an error. `POST /api/board/tasks` appends a backlog row with `next_id` and an optional spec path, then renders and writes the file; an empty task is 400. `POST /api/board/tasks/{id}/move` validates the target status (400) and the id (404); for `done` it reuses `_unchecked_spec_items` — any unchecked `- [ ]` criterion returns 409 with the missing items and leaves the file untouched. Mutations are never auto-committed; like any other edit they reach git only through the commit gate. ADR 2026-10-23-kanban-board stays binding: markdown is the source of truth.

**Console:** the browser loads `/` from `<runtime>/console/dist` in machine mode; a topbar project selector lists `GET /api/projects` and every request carries `?project=<id>`, with the choice persisted in `localStorage.osp_project` and views reloaded on change. An empty registry shows a "run the installer first" state instead of empty views. Each view then fetches the same-origin JSON API for the selected project. Roles reads `/api/roles` + `/api/roles/{id}/activation`; Work logs reads `/api/roles` + `/api/worklogs` and builds the constellation client-side; Modules reads `/api/modules` and can `POST /api/modules/refresh`; Board reads `/api/board` and can `POST /api/board/tasks` and `/api/board/tasks/{id}/move`. Canvas views keep their own pan/zoom state and use deterministic seeded layouts, so a reload reproduces the same picture.

**Workflow dispatch:** `/osp-workflow` checks health, starts the server only when down (`server_started` recorded), syncs, confirms a 1–4 role cast, and calls `POST /api/runs`. For each role sequentially it loads the activation bundle, dispatches one sub-agent, and waits. The sub-agent works test-first and submits `POST /api/commits/requests`; the main agent reviews evidence and calls `approve` or `reject`. Approval runs the commit gate and returns the hash; the main agent then calls `POST /api/worklogs` with that hash and `run_id`. `POST /api/runs/{id}/close` records `completed|failed|blocked`; `roleloader stop` runs only when the workflow started the server.

**Constellation payload:** nodes = work logs (id, role_id, date, summary, files, commit_hash, degree); hubs = roles (id, name, icon, color); links = role membership (`role`), shared file (`file`, one link per shared file pair), same local date (`date`). Payload order is deterministic (date desc, id asc) so the client's seeded layout is stable.

## Boundaries

- Localhost only; no auth, no TLS, no multi-user. The bind stays `127.0.0.1` even in machine mode.
- Machine runtime holds code and the environment only; roles, work logs, board, runs, and docs stay inside the project and in git. One server instance serves every registered project.
- Dev mode (`create_app(root=...)` with no `.osp/config.json`) keeps single-root `cwd` behavior and is the regression guard for the multi-project paths.
- Trae is the only implemented host; `osp install <project> [--agent trae]` defaults to Trae and rejects unsupported agents with `available: trae`. `--agent` and `install.json.agent` retain the existing adapter seam; no other host or generic adapter layer is implemented.
- Module analysis is import-level Python only; no call graph, dynamic imports, or cross-language edges.
- The console is read-only except board add/move (`POST /api/board/tasks` and `/api/board/tasks/{id}/move`) and project selection; role authoring stays in `roleloader new` and TOML. Display renames are TOML edits plus `sync`; an id change is only the explicit `osp role-rename` / `rename-role` migration (project roles, one transaction, backup + rollback, no aliases, old id 404), and the console never authors it. Board mutations are not auto-committed.
- No LLM calls, embeddings, or semantic memory; "constellation" is a visualization.
- The M6 installer is Windows-only and per-user: no admin, no HKLM, no machine-wide install. It writes only the chosen install directory, `HKCU\Environment\Path`, and the HKCU uninstall key.
- Install-time network is zero by design; the payload is bundled. Code signing, auto-update, MSI/WiX, macOS/Linux installers, and other host adapters are out of scope. `build/` is untracked and nothing under it is committed.
- Docker is not delivered now. M5 documents feasibility; the spike moves to M7/future, while M6 delivers the Windows installer. A container would run only server, console, board, and commit gate, while hooks and sub-agents stay on the host, and multiple projects would need host↔container path mapping. `OSP_ROLE_PORT` and `OSP_ROLE_DB` keep the process container-ready.
