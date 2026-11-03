# Features — OSP role management system

## Feature list

| # | Feature | Priority | Status |
|---|---|---|---|
| F1 | Role packages + BMAD migration | P0 | draft |
| F2 | SQLite schema and store | P0 | draft |
| F3 | Local FastAPI server | P0 | draft |
| F4 | `roleloader` command | P0 | draft |
| F5 | Activation bundle | P0 | draft |
| F6 | Work logs + commit requests | P0 | draft |
| F7 | Module snapshot ingestion | P0 | draft |
| F8 | Console: profiles + work-log list | P0 | draft |
| F9 | Console: constellation view | P0 | draft |
| F10 | Console: module graph view | P0 | draft |
| F11 | Workflow role dispatch | P0 | draft |
| F12 | Docker packaging | P2 | deferred |
| F13 | Kanban in the local server | P0 | draft |
| F14 | Machine runtime + multi-project installer | P0 | draft |
| F15 | Windows installer + `osp` CLI | P0 | draft |

## F1: Role packages + BMAD migration

- **What it does:** Every role becomes a directory `roles/<role-id>/` containing `role.toml` (profile, activation, menu) and `SKILL.md` (activation and behavior). The 4 OSP stage roles are `osp-analyst`, `osp-architect`, `engineer`, `reviewer`; the 6 BMAD personas are `analyst`, `architect`, `builder`, `dev`, `pm`, `ux-designer`. The 19 BMAD workflow skills are ported to `skills/osp-*/SKILL.md` and role menus use `skill = "osp-<name>"`; there are no external skill references.
- **Flow:** `roleloader sync` scans `roles/*/role.toml` → validates required fields → upserts profile and menu rows.
- **Edge cases:** Duplicate role id → reject the package, keep the previous row. Missing required field → report the field and skip. A menu item must name exactly one action (`skill`, `prompt`); unknown skill names are the author's responsibility to keep in `skills/`. A package may be edited by hand; sync is idempotent. A display-name edit keeps work logs attached by `role_id` and renders the current name; changing the id or deleting the folder by hand is not a rename (the row goes inactive and the old id keeps the logs). New roles start with zero logs. A deliberate id change is the explicit `osp role-rename` / `rename-role` migration, which moves the package, ledger, work logs, commit requests, and run role arrays and records a `role_events` `id_rename` row; project roles only, no aliases.

## F2: SQLite schema and store

- **What it does:** A single SQLite database at `.osp/roles.db` stores roles, menus, work logs, commit requests, workflow runs, role events (id migrations), graph snapshots, modules, and module edges. The role files remain the authoring source; the database is a rebuildable index plus the append-only operational record.
- **Flow:** schema init on server start; foreign keys and WAL enabled; migrations are idempotent `CREATE TABLE IF NOT EXISTS`. A role-id migration runs as one transaction: insert the new role, move menus/logs/requests, rewrite run role arrays, delete the old row, and insert the `role_events` `id_rename` row.
- **Edge cases:** Existing DB from an older schema → add missing tables/columns, never drop data. Corrupt DB → rename it to `.osp/roles.db.bak-<timestamp>` and create a fresh one with a warning.

## F3: Local FastAPI server

- **What it does:** Serves the JSON API and the built console on `127.0.0.1:6677` (override `OSP_ROLE_PORT`). Endpoints cover health, roles, activation, work logs, commit requests, modules, runs, and shutdown.
- **Flow:** `roleloader serve` spawns `uv run python -m server`, waits for `/api/health`, writes a PID file; `roleloader stop` terminates it.
- **Edge cases:** Port already in use by another process → fail with a readable message, do not kill it. Server already running → reuse it. Invalid JSON → 422 with field details.

## F4: `roleloader` command

- **What it does:** Node.js CLI (zero runtime dependencies) and a `/roleloader` slash command: `list`, `sync`, `load <id...> [--json|--prompt]`, `new`, `rename-role <old> <new> [--project <id|path>] [--dry-run] [--yes]`, `serve`, `stop`, `status`.
- **Flow:** `new` asks for id, name, title, icon, role, identity, communication style, principles, and menu items; writes the package, creates an empty `worklog.jsonl`, and calls the API to sync. `rename-role` (installed: `osp role-rename`) backs up the package and ledger under `.osp/migrations/<timestamp>-<old>/`, holds `.osp/roles.migration.lock`, moves and rewrites them, calls `POST /api/roles/{old}/rename`, and rolls the files back if the call fails.
- **Edge cases:** Existing id → refuse unless `--force`. Invalid slug → explain the rule. Server down → still write files and print "run sync later". Non-interactive input ends early → abort without partial files. `rename-role` refuses an invalid or same id (400), an unknown old id (404), an existing target (409), and a runtime/default role (409); without `--dry-run` it requires `--yes`; a successful migration leaves the commit to the request/approve gate.

## F5: Activation bundle

- **What it does:** `GET /api/roles/{id}/activation` returns the profile, `SKILL.md` text, the latest 5 work logs, the latest 5 ADR entries (title + excerpt), and a project-context excerpt from `.osp/context/`.
- **Flow:** workflow calls `roleloader load <ids...> --prompt`, which renders one prompt block per role.
- **Edge cases:** No logs or ADRs → empty lists, not an error. Missing context digest → omit the section and say so. Unknown role → 404 with the closest ids.

## F6: Work logs + commit requests

- **What it does:** A sub-agent posts a commit request (role, files, message, diff summary, test evidence). The main agent lists pending requests and approves or rejects. Approval makes the server run `git add -- <files>` and `git commit -m <message>`, then store the commit hash. A work log is appended to SQLite and `.osp/roles/<id>/worklog.jsonl`.
- **Flow:** request → pending → review → approve/reject → commit hash → log.
- **Edge cases:** Tree changed since the request → 409, resubmit. File outside the repo or untracked secret → reject. Tests not green → the main agent must reject; the server records the decision. No push ever.

## F7: Module snapshot ingestion

- **What it does:** Reuses `scripts/osp_graph.py` (`extract_imports` + Louvain + PageRank + split) to store a snapshot of modules and import edges. The console reads the latest snapshot.
- **Flow:** `POST /api/modules/refresh` → run analysis → insert `graph_snapshots`, `modules`, `module_edges` → `GET /api/modules` returns the latest snapshot.
- **Edge cases:** No Python files → honest empty snapshot with a receipt. Isolated modules → included with `isolated=true`, not clustered. Re-running replaces the snapshot, never appends duplicates.

## F8-F10: Console

- **What it does:** A TypeScript single-page console (compiled by `tsc`, no framework) served by FastAPI.
  - Profiles: card grid and a detail panel (persona, principles, activation, menu, recent logs).
  - Work logs: filterable list and a constellation view. Nodes are logs, roles are hubs; edges are role membership, shared files, and same-day ties. Link colors encode relation type; node colors encode role; brightness encodes degree; labels show log summaries.
  - Modules: interactive graph with community clusters, purpose labels, reference arrows, hub glow, search, and hover details. Layout is deterministic and stable across visits.
- **Edge cases:** Empty data → explicit empty states. Large graphs → cap rendered labels, keep interaction responsive. No server → a clear "start the server" banner.

## F11: Workflow role dispatch

- **What it does:** `/osp-workflow` keeps requirement mining and docs, then starts the server if needed, calls `roleloader`, and dispatches one sub-agent per selected role, sequentially. Each sub-agent follows the old-school skill, submits a commit request, waits for the gate, and writes a log. The main agent closes write-back and stops the server only if this workflow started it.
- **Edge cases:** Role selection ambiguous → one short confirmation. A sub-agent fails → stop the chain, record a blocked log, do not commit. Server was already running → leave it running.

## F12: Docker packaging (deferred)

- **What it does:** Future `Dockerfile` + `docker-compose.yml` exposing 6677 with the DB mounted from a volume. Not in M1-M3; the server reads `OSP_ROLE_PORT` and `OSP_ROLE_DB` so packaging needs no code rewrite.

## F13: Kanban in the local server

- **What it does:** The board at `.osp/kanban.md` becomes a server citizen. `GET /api/board` returns the rows plus one count per status; `POST /api/board/tasks` appends a backlog row with an auto id and an optional spec path; `POST /api/board/tasks/{id}/move` moves a row under the same done-gate as `scripts/osp_board.py`. `roleloader` gains `board [--json]`, `board-add "task" [--spec path]`, and `board-move <id> <status>`; the console gains a Board tab with four columns (backlog / doing / blocked / done), move buttons, and an add form.
- **Flow:** the server re-reads `.osp/kanban.md` per request and reuses the script's parse/render and done-gate → add validates a non-empty task, move validates the status and id, and a done move checks the row's Spec for unchecked `- [ ]` criteria → the console reads `/api/board` and posts add/move; a refused move prints the reason with exit 1 in the CLI and appears inline with the missing criteria in the console, followed by a fresh board read.
- **Edge cases:** Missing board file → empty board, not an error. Empty task → 400. Unknown status → 400; unknown id → 404. A done move whose Spec still has unchecked criteria → 409 with the missing items and no file change — never hand-edit statuses. Board mutations are never auto-committed; they go through the commit gate like any other change. Markdown stays canonical (ADR 2026-10-23-kanban-board).

## F14: Machine runtime + multi-project installer

- **What it does:** OSP installs once per machine into a custom runtime directory and serves many projects from one server instance. The runtime (`--runtime-dir`, default `%LOCALAPPDATA%\osp` / `~/.local/share/osp`) holds `server/`, `console/dist/`, the default `roles/`, `templates/`, runtime `scripts/`, `.venv/`, `runtime.json` (`version`, `port`, `python`), and `projects.json`, the registry `{version, projects:[{id, name, root, added_at}]}`. Each project keeps `.trae/`, a thin `scripts/` (`osp_hook.py` + `roleloader.mjs`), a seeded `roles/`, `.osp/config.json` (`project_id`, `runtime_dir`), its own `.osp/roles.db`, `.osp/roles/*.jsonl`, `.osp/kanban.md`, and `docs/`. `python scripts/osp_install.py` (standard library only) wires one project; the console gains a project selector.
- **Flow:** install the runtime → create the venv (uv when available, else pip) → copy `.trae/` and the thin scripts → merge `hooks.json` with a backup → seed roles → write `.osp/config.json`, the marked `.gitignore` block, and `.osp/install.json` → start or reuse the server → `POST /api/projects` → read `GET /api/projects` back. Every later API call carries `?project=<id>`; a missing parameter resolves `OSP_PROJECT` → the sole project → 400 `PROJECT_REQUIRED`. `roleloader` resolves the same way (`--project` → `OSP_PROJECT` → `./.osp/config.json` → dev-mode `cwd`).
- **Edge cases:** A repo without `.osp/config.json` is dev mode — `create_app(root=...)`, `cwd`, single root, no installer needed (this repo and its tests). Only `runtime.json` stores the port; a busy port moves to the next free one and projects never copy a port. A duplicate project directory gets `-2`, `-3` in its id — never a hash. A project root that was moved or deleted is reported `missing` by `GET /api/projects`; `DELETE` unregisters it without touching data. An existing `hooks.json` is backed up as `hooks.json.bak-<timestamp>` and only `osp_hook.py`-missing entries are appended; `--force` overwrites. `--upgrade` refuses to overwrite locally modified files unless `--force`. `--uninstall-project` keeps `roles/`, `docs/`, and `.osp/kanban.md`. `--no-venv` covers offline and test installs; `--dry-run` prints the plan. Deleting `.osp/roles.db` and running `roleloader sync` rebuilds that project's index. Only `--host trae` is implemented; another host reports "not implemented" and `install.json.host` records the seam. Docker is documented as feasible with boundaries but deferred, not shipped.

## F15: Windows installer + `osp` CLI

- **What it does:** A per-user Windows installer that needs no Python, Node, uv, or repository checkout. `python scripts/build_installer.py` produces `build/osp-setup.exe` — a PyInstaller one-file `--windowed` executable with a tkinter wizard. The user picks a directory (default `%LOCALAPPDATA%\Programs\OSP`) and the installer lays down the machine runtime plus an offline payload: bundled Python 3.12 managed by uv, `uv.exe`, portable `node.exe` with licenses, vendored `fastapi`/`uvicorn`, and the repo assets. It creates `.venv` with `uv venv --python <bundled python>`, copies the vendored packages, and writes `runtime.json`, an empty `projects.json`, `cli/osp.py`, `bin\osp.cmd`, `bin\python.cmd`, `bin\node.exe`, and `bin\uv.exe`. `<install>\bin` is appended to `HKCU\Environment\Path` exactly once, so `osp` works from any directory; `--no-path` skips the edit. `osp` exposes `install <project>`, `serve`, `status`, `stop`, `projects`, and delegates `roles|board|board-add|board-move|run-start|run-close|request|requests|approve|reject|log` to the bundled `roleloader.mjs`. `osp install` wires a project (`.trae`, thin scripts, roles seed, hooks merge + backup, `.osp/config.json`, registry) and the machine server serves it. Uninstall removes the install tree, the PATH entry, and the HKCU uninstall key but keeps `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/`. `build/` is gitignored and nothing under it is committed.
- **Flow:** double-click `osp-setup.exe` → the wizard validates the chosen directory → copy `payload/` → `uv venv` from the bundled Python → copy the vendored packages → write `runtime.json` and an empty `projects.json` → write the shims → append the PATH entry and write the uninstall key → finish. Then `osp install <project>` → `osp serve` → `osp status` prints the runtime directory, port, and project count from any cwd → the console selector lists the project. Building runs `python scripts/build_installer.py`; `--skip-download` reuses cached downloads, `--no-exe` stages `build/payload/` only, and `--silent --dir <tmp> --no-path` is the headless test install.
- **Edge cases:** No admin → per-user default and no elevation prompt; the installer refuses an unwritable directory before writing. Existing system Python/Node → `bin` is appended after existing entries and the shims fill gaps only; system installs are never edited. `<install>\bin` already on PATH → no duplicate (case-insensitive, idempotent), and uninstall removes exactly that entry. `--no-path` → `osp` is callable as `<install>\bin\osp.cmd` only. AV quarantine or slow extraction of the one-file exe → the staged fallback (`build/payload/` + `osp-setup.cmd`) is documented. Missing bundled licenses → the build fails; `payload/licenses/` ships Python, Node, and uv licenses. Uninstall never touches project data. Out of scope: macOS/Linux, code signing, auto-update, MSI/WiX, Docker (moved to M7/future), other hosts, and rewriting roleloader in Python.
