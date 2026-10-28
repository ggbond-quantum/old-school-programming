# Roadmap — OSP role management system

## Priority matrix

| Feature | Value | Cost | Order |
|---|---|---|---|
| F1 Role packages + migration | high | medium | 1 |
| F2 SQLite schema | high | low | 2 |
| F3 Local server | high | medium | 3 |
| F5 Activation bundle | high | low | 4 |
| F4 roleloader | high | medium | 5 |
| F6 Work logs + commit gate | high | high | 6 |
| F7 Module snapshot | high | medium | 7 |
| F8 Profile + list console | high | medium | 8 |
| F9 Constellation view | high | high | 9 |
| F10 Module graph view | high | high | 10 |
| F11 Workflow dispatch | high | high | 11 |
| F13 Kanban in the local server | high | medium | 12 |
| F14 Machine runtime + multi-project installer | high | high | 13 |
| F15 Windows installer + `osp` CLI | high | high | 14 |
| F12 Docker packaging | medium | low | deferred (M7/future) |

## Milestones

### M1 — Role packages, database, API, roleloader

**Includes:** F1, F2, F3, F4, F5, F6 (API), F7 (ingestion), plus tests and docs.

**Definition of done:**
- 10 role packages + 5 capability docs exist and sync cleanly.
- `.osp/roles.db` schema is created and idempotent.
- The server answers on 6677, serves health/roles/activation/logs/commits/modules/runs/shutdown.
- `roleloader list|sync|load|new|serve|stop` work.
- Work log append writes both SQLite and `.osp/roles/<id>/worklog.jsonl`.
- Commit request approval commits exactly the listed files; rejection and stale-tree paths are tested.
- Module refresh stores a real snapshot of this repo.
- `uv run pytest` and `node --test` pass; evidence is shown.

### M2 — TypeScript console

**Includes:** F8, F9, F10; role profiles, work-log list, constellation, module graph.

**Definition of done:**
- The console loads at `http://127.0.0.1:6677/` and renders the real M1 data.
- Constellation: zoom, pan, hover, click, role filter, edge-type toggle, stable layout.
- Module graph: community clusters, purposes, reference arrows, hub glow, search, hover.
- Empty/error states are visible and honest.
- Browser verification with screenshots is recorded.

### M3 — Workflow dispatch

**Includes:** F11 plus README/docs updates and the `/roleloader` command copy.

**Definition of done:**
- `/osp-workflow` starts the server only when needed, loads roles, dispatches sequentially, gates commits, writes logs, and stops the server it started.
- One real two-role run is recorded with two approved commits and two logs.
- The existing requirement/bug lines and evidence gate still work.
- Commands are synced to `commands/` and `.trae/commands/`.

### M4 — Kanban in the local server

**Includes:** F13 — board endpoints, `roleloader` board verbs, and the console Board tab; `.osp/kanban.md` stays canonical.

**Definition of done:**
- `GET /api/board` returns rows plus one count per status from `.osp/kanban.md` (re-read per request); a missing file is an empty board, not an error.
- `POST /api/board/tasks` appends a backlog row with an auto id and optional spec path (201); an empty task is 400.
- `POST /api/board/tasks/{id}/move` moves a row; a bad status is 400, an unknown id 404, and a gated done move is 409 with the missing Spec criteria and no file change.
- `roleloader board`, `board-add`, and `board-move` work and appear in `--help`; a refused move exits 1.
- The console Board tab shows four columns, cards with id/task/spec/updated/note, move buttons, and an add form; `cd console && npm run build` stays green.
- `tests/test_board.py` and the node tests cover read, add, move, the gate, 400, and 404; existing pytest, `node --test`, and evals stay green.
- TRD (module map, API surface, board flow, console boundary), README, `docs/README.md`, and `commands/roleloader.md` (+ `.trae` copy) are updated; board mutations are never auto-committed.

### M5 — Machine runtime and installer

**Includes:** F14 — a machine-level runtime at a custom `--runtime-dir`, the `projects.json` registry, per-project SQLite, the `?project` API convention, `roleloader --project`, the stdlib installer, and the console project selector. Trae stays the only host; Docker stays documented but unbuilt.

**Definition of done:**
- A machine runtime installs once at a custom `--runtime-dir`; `runtime.json` stores version, port, and python; two projects share one server instance and one port.
- Project isolation: roles, work logs, board, and runs read and write only the selected project's root; each project has `.osp/roles.db`; deleting it and running `roleloader sync` rebuilds the index.
- Dev mode is unchanged: a repo without `.osp/config.json` runs from `cwd` through `create_app(root=...)`, and every existing pytest and node test stays green.
- `python scripts/osp_install.py` installs two temporary projects end to end (`--no-venv --python <repo venv>`): runtime copy, `.trae` copy, hooks merge with backup, roles seed, `.osp/config.json`, registry write, and a health read that lists both projects.
- The console has a project selector; Roles, Work logs, Modules, and Board follow the selected project, and the choice persists in `localStorage`; `cd console && npm run build` stays green.
- The new ADR, TRD architecture/conventions, PRD F14, roadmap M5, README, `docs/README.md`, and `commands/roleloader.md` (+ `.trae` copy) are synced; `python scripts/osp_init.py` runs; the Spec and `.osp/plan.md` are checked.
- The Docker feasibility verdict is documented and the spike is deferred to M7/future; no Dockerfile ships in this milestone.

### M6 — Windows installer, offline payload, `osp` CLI

**Includes:** F15 — a PyInstaller one-file `build/osp-setup.exe` with a tkinter wizard, per-user install, offline payload, `osp` CLI, PATH and uninstall. Docker moves to M7/future.

**Definition of done:**
- M6 C1 `python scripts/build_installer.py` produces `build/osp-setup.exe` (PyInstaller one-file) plus a staged payload; `build/` is gitignored; `--skip-download` and `--no-exe` work.
- M6 C2 The installer runs per-user without admin, defaults to `%LOCALAPPDATA%\Programs\OSP`, and lets the user choose the install directory.
- M6 C3 The payload is fully offline: bundled Python, `uv.exe`, portable `node.exe`, vendored fastapi/uvicorn; the installer creates `.venv` with uv and copies the vendored packages — no network at install time.
- M6 C4 `bin\osp.cmd`, `bin\python.cmd`, and `bin\node.exe` are written; `<install>\bin` is appended to `HKCU\Environment\Path` exactly once; `osp status` works from any directory; `--no-path` skips the PATH edit.
- M6 C5 `osp` exposes `install <project>`, `serve`, `status`, `stop`, `projects`, and delegates `roles|board|board-add|board-move|run-start|run-close|request|requests|approve|reject|log` to the bundled roleloader; `osp install` wires a project and the machine server serves it.
- M6 C6 Uninstall removes the install tree, the PATH entry, and the HKCU uninstall key; it keeps `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/`.
- M6 C7 ADR, TRD (build/CLI/PATH), PRD F15, roadmap M6, and README are synced; pytest and node tests stay green; a live silent install → `osp` from another cwd → project wiring → uninstall smoke is recorded.
- Out of scope: macOS/Linux, code signing, auto-update, MSI/WiX, Docker (M7/future), other hosts, and rewriting roleloader in Python.

## Deferred

- **Docker packaging (F12):** feasible with boundaries (server, console, board, and commit gate in the container; hooks and sub-agents on the host; host↔container path mapping for multiple projects; still `127.0.0.1`). M5 documented the verdict; the spike is now M7/future, while M6 delivers the Windows installer. The server keeps `OSP_ROLE_PORT` and `OSP_ROLE_DB` overridable so a container needs no code change.
- **Other host adapters (codex, claude, Hermes, deepseek harness, kimi code, pi):** M5 ships only the `--host` / `install.json.host` seam; adapters are future work.
- **Editing roles in the console:** read-only in this scope; role authoring stays in `roleloader new` and TOML.
- **Remote/multi-user access and auth:** localhost only.
- **Semantic memory, embeddings, consolidation:** explicitly out of scope; this is a work-log and module inspector, not a Hindsight memory engine.
- **Cross-language module analysis:** import-level Python graph only.
