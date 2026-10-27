# ADR: A machine-level runtime serves many projects from one server instance

- Date: 2026-10-28
- Status: accepted

## Context

ADR [2026-10-27-role-system-database-and-server](2026-10-27-role-system-database-and-server.md) chose files-as-truth plus a localhost FastAPI server, a TypeScript console, and a Node `roleloader`. ADR [2026-10-23-kanban-board](2026-10-23-kanban-board.md) made `.osp/kanban.md` the canonical, gated board. Both decisions still hold.

Those decisions, however, assume one project root and the current working directory, and they still assume this repository is cloned to run:

- `server/app.py`: `DEFAULT_ROOT = Path(__file__).resolve().parents[1]`; `create_app(root=...)` puts one root on the app state; no route has a project concept.
- `server/__main__.py`: the root comes from `OSP_ROOT`, the port from `OSP_ROLE_PORT` (6677).
- `server/db.py`: `OSP_ROLE_DB` or `.osp/roles.db`, resolved against the cwd; one connection.
- `scripts/roleloader.mjs`: `rolesDir()` is `cwd/roles`; the PID and log live under `cwd/.osp`; the interpreter is `cwd/.venv` else `python`; `serve` runs `python -m server` in the cwd.
- `console/`: same-origin requests with no project parameter, served from `root/console/dist`.

So another person cannot use the plugin without cloning this repo, building a Python environment per project, and working in one project at a time. The blocker is the single-root/cwd assumption, not missing features. M5 (Spec `docs/specs/2026-10-28-role-system-m5.md`, PRD F14) turns the plugin into something installable.

## Decision

Install the runtime once per machine, at a custom `--runtime-dir` (default `%LOCALAPPDATA%\osp` on Windows, `~/.local/share/osp` elsewhere), and let one server instance serve many projects from a registry.

1. **Runtime directory — code and environment only:** `server/`, `console/dist/`, default `roles/`, `templates/`, runtime `scripts/`, `.venv/`, `runtime.json` `{version, port, python}`, and `projects.json`, the registry `{version, projects: [{id, name, root, added_at}]}`.
2. **Project directory — data, roles, docs, board, all in git:** `.trae/` plugin deployment, a thin `scripts/` (`osp_hook.py` + `roleloader.mjs`), a seeded `roles/`, `.osp/config.json` (`project_id`, `runtime_dir`), `.osp/roles.db`, `.osp/roles/*.jsonl`, `.osp/kanban.md`, `docs/`, and the installer manifest `.osp/install.json`.
3. **Single instance, many projects.** The server reads `projects.json` at start, opens one SQLite connection per registered project lazily, and closes every connection in the lifespan shutdown. The port lives only in `runtime.json`; projects never store a port.
4. **Project addressing.** `GET|POST|DELETE /api/projects` manages the registry; every other business route accepts `?project=<id>`. A missing parameter resolves in order: `OSP_PROJECT` → the sole registered project → 400 `PROJECT_REQUIRED`.
5. **Project id** = the directory-name slug; collisions append `-2`, `-3`. No hashing — the OSP no-unrequested-hash rule covers identifiers too.
6. **Install** = `python scripts/osp_install.py` (standard library only): runtime copy, venv (uv when available, else `venv` + pip), project copy, hooks merge with backup, roles seed, config, a marked `.gitignore` block, registry write, and the manifest.
7. **Dev mode unchanged.** A repo without `.osp/config.json` keeps `create_app(root=...)` single-root behavior, so this repo, its tests, and `/osp-workflow` run with no configuration.
8. **Host seam.** `--host trae` is the only implemented host; `install.json.host` and a future `adapters/<host>/` leave room for others without moving directories now.

## Alternatives considered

- **Project-vendored runtime** (copy `server/` and a `.venv` into every project) — rejected: repeats the Python environment per project, bloats each repository, and upgrades N times; that is the current pain, encoded.
- **Install as a pip/npm tool** (`pipx install osp`, `npx osp`) — rejected for M5: a package would still need the runtime assets and a project bootstrap, and it adds a publishing channel before the product shape is stable. The installer is the seam where a package manager can be added later.
- **One server process per project** — rejected: N ports, N PID files, N upgrades, and a console that cannot switch projects without knowing each port. A registry plus one port is the boring option.
- **A database registry instead of `projects.json`** — rejected: the registry is machine state, not project data; a small JSON file is readable and repairable by hand.
- **Hashing paths into project ids** — rejected: opaque ids defeat the read-every-file rule and collide differently on Windows and POSIX.

## Consequences

- Positive: one install, one port, one console for every project; project data and roles stay in git while the runtime stays disposable; a missing project DB is rebuilt by `roleloader sync`; dev mode keeps its zero-config regression guard.
- Negative / costs: a runtime directory that must be kept current (`--upgrade`), a registry that drifts when a project is moved (health marks the root `missing`), and two address forms (dev root vs `?project`) that tests must keep honest.
- Follow-ups: M6 Docker spike (below); host adapters behind `--host`; registry repair on `--upgrade`.

## Docker: feasible with boundaries (M6, not implemented in M5)

- Verdict: **feasible, but bounded.** A container removes the repeated Python environment; it does not distribute the plugin.
- Shape: `python:3.12-slim` + `git`, the runtime baked in, `OSP_RUNTIME_DIR=/app`, port 6677, `127.0.0.1:6677:6677`, projects mounted under `/projects`, the registry in a volume.
- Boundaries: hooks, commands, and sub-agents still run on the host, so the container runs only server, console, board, and commit gate; the commit gate needs git plus `user.name/email` and CRLF/ownership handling; multiple projects need a host↔container path mapping in the registry; Windows Docker Desktop adds path and permission differences; no remote access — the bind stays `127.0.0.1`.
- Plan: M5 stabilises the machine runtime; M6 is a spike with `docker/Dockerfile` + `docker/compose.yaml` and a two-project verification record, then a decision on whether it becomes a supported channel.

M5 ships no Dockerfile.
