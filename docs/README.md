# OSP Project Documentation

Durable project documents live here (committed). Session runtime state lives in `.osp/` (state/ledger gitignored): `.osp/capabilities.md` is the generated native capability handoff table (skills/plugins/MCP/CLIs — filesystem/config scan only), beside `.osp/state.md`, `.osp/plan.md`, and the regenerable `.osp/context/` digests. Personal research and design inputs live in `docs/intent/` and `docs/research/` (gitignored).

## Document types

| Type | Location | Naming | Form |
|---|---|---|---|
| Plan | `docs/plans/` | `<yyyy-mm-dd>-<title>.md` | single file |
| ADR | `docs/adr/` | `<yyyy-mm-dd>-<title>.md` | single file |
| Spec | `docs/specs/` | `<yyyy-mm-dd>-<title>.md` | single file |
| PRD | `docs/prd/` | `<yyyy-mm-dd>-<title>/` | directory: index / business / features / user-flows / roadmap / structure |
| TRD | `docs/trd/` | `<yyyy-mm-dd>-<title>/` | directory: index / architecture / conventions |

Titles: lowercase ASCII slugs, hyphenated. Scaffold any type with the `/osp-doc` skill; canonical templates live in [`templates/`](../templates/) (each carries a word budget).

## Size tiers — right-size the process

Small tasks must not pay the heavy-doc tax (feasibility R11 / BMad sizing):

- **T-small** (bug fixes, tiny changes): no durable docs — use the session checklist `.osp/plan.md`. Add an ADR only if a real architectural decision was made.
- **T-medium** (a small feature): Plan + Spec.
- **T-large** (feature sets / product changes): PRD + TRD + Spec + Plan.

## Read-on-demand — who reads what

Role packages in [`roles/`](../roles/) define each role's Mission / Reads / Produces / Checklist (`role.toml` + `SKILL.md`); the matrix below is derived from them. Menu actions point at local workflow skills in [`skills/osp-*`](../skills/). Single-agent mode: one agent wears the hats in sequence (per `/osp-workflow`); Phase 5 mode: a task card assigns a role package to a sub-agent.

- Requirement analyst → PRD `business.md` + `features.md`
- Engineer → TRD `conventions.md` + the active Spec (+ `features.md` for flows)
- Architect → ADRs + TRD `architecture.md`
- Reviewer → the active Spec's acceptance criteria

## Evidence-gate contract

Durable acceptance criteria live in the active **Spec**. While a task runs, `.osp/plan.md` mirrors or cites them; the Stop hook reads `.osp/plan.md` only — no hook changes needed.

### `.osp/plan.md` format (session checklist, gitignored)

```markdown
# Session checklist

- Task: <one line>
- Spec: docs/specs/<yyyy-mm-dd>-<title>.md (or "none — T-small")
- Stage: requirement | spec | dev | write-back

## Completion criteria (mirrored from the active Spec)

- [ ] <criterion>
- [ ] <criterion>

## Write-back items

- [ ] ADR needed? <...>
- [ ] TRD affected? <...>
- [ ] Structure changed? → python scripts/osp_init.py
```

Created and maintained by `/osp-workflow`; the Stop hook scans the `- [ ]` lines, so keep that exact checkbox syntax.

## Bootstrap contract (Phase 3)

`/osp-bootstrap` skill (or `python scripts/osp_bootstrap.py`) distills repo setup into `.osp/bootstrap/contract.md`: install steps (recorded only — side-effectful, never auto-run) and verify steps (really executed, real exit codes), extracted from README.md, known dependency manifests, CI `run:` lines and Makefile targets. Freshness evidence is append-only in `.osp/bootstrap/trajectory.jsonl` (gitignored). Failed verifies enter an agent-driven repair loop — budget 5 attempts, then BLOCKED escalation. L0 boundary: line-scan only — no AST, no container isolation.

## Import graph (L0.5)

`/osp-graph` skill (or `python scripts/osp_graph.py`) decomposes the project's Python imports along the standard route — AST extraction → Louvain communities → PageRank hubs — into `.osp/context/graphs/imports.md` (mermaid clusters + hub highlight + module purposes + isolated list + receipt) and `imports.dot` (the renderer/panel seam). Zero-dependency, regenerable on demand (outputs gitignored). Honest boundary: import-level only — no call graph, dynamic imports, or cross-language analysis; the archex L1 seam replaces it when connected. Built test-first (evals/test_osp_graph.py); see ADR 2026-10-23-import-graph-l05. The dsh validation round added: module purposes (docstring first line), an isolated-modules section, src-layout package resolution, and agent/CI config-dir exclusion — evidence in docs/research/2026-10-23-osp-graph-dsh-validation.md.

## Module evaluation (L0.5)

`/osp-eval` skill (or `python scripts/osp_eval.py`) scores the import graph's partitions in `.osp/context/metrics/module-eval.md` + `.json`: **MQ/TurboMQ** (cohesion vs coupling of a partition; TurboMQ supports edge weights) and **MoJoFM** (exact Move/Join distance from the recovered Louvain partition to a reference, normalized by `n - |reference clusters|`). The reference is `.osp/context/reference.json` (`{"clusters": {"label": ["module", ...]}}`) when valid; otherwise the directory layout. Invalid/partial/duplicate JSON is rejected with the reason in the receipt. Isolated modules carry no structural evidence and are excluded from scoring, not silently clustered. Honest boundary: import-level only — no call graph, dynamic imports, or cross-language analysis; MQ/TurboMQ score the partition, not code quality, and MoJoFM is a distance to a reference, not absolute correctness. Built test-first (`evals/test_osp_eval.py`); see ADR 2026-10-23-module-eval-metrics. Outputs are regenerable and gitignored.

## Kanban (Phase 4)

`/osp-board` skill (or `python scripts/osp_board.py`) manages the cross-session task pool at `.osp/kanban.md` — a durable, **committed** markdown table (id | task | status | spec | updated | note; backlog/doing/blocked/done). The session checklist keeps its role; state.md's Current task mirrors the doing row. A move to done is hard-gated: the row's Spec must have every `- [ ]` criterion checked, otherwise the move REFUSES with the missing items listed — never hand-edit statuses. See ADR 2026-10-23-kanban-board.

The board is a local file operation, not a server surface: `roleloader board*` shells out to `python scripts/osp_board.py` with `TRAE_PROJECT_DIR=<project root>`, so `.osp/kanban.md` stays canonical and no server is required:

| Verb | Effect |
|---|---|
| `roleloader board [--json]` | rows plus one count per status from `.osp/kanban.md` (missing file → empty board) |
| `roleloader board-add "task" [--spec path]` | append a backlog row with an auto id; an empty task is refused |
| `roleloader board-move <id> <status>` | move a row; a bad status, unknown id, or gated done move prints the reason and exits 1 |

A refused move prints the missing Spec criteria and exits 1 with the file unchanged. There is no board HTTP API and no console Board tab. Board mutations are never auto-committed — they go through the commit gate like any other change.

## Role server + roleloader (M1)

`node scripts/roleloader.mjs serve` starts a localhost FastAPI server on port 6677 (`OSP_ROLE_PORT` / `OSP_ROLE_DB` override the port and database). It indexes the role packages into `.osp/roles.db` (SQLite, WAL, foreign keys — a rebuildable index, never the authoring source) and records per-role work logs (mirrored to `roles/<id>/worklog.jsonl`), commit requests, and module snapshots.

| Verb | Effect |
|---|---|
| `status` | health probe + PID |
| `sync` | parse `roles/*/role.toml`, validate, upsert changed rows, report `N roles, E errors` |
| `list` | id, name, title, icon, menu count |
| `load <id> --json\|--prompt` | activation bundle: profile + `SKILL.md` + 5 latest logs + 5 latest ADRs + project-context excerpt |
| `new <id> --name --title --icon` | scaffold `roles/<id>/role.toml` + `SKILL.md`; refuses duplicate ids and bad slugs |
| `rename-role <old> <new> [--project <id|path>] [--dry-run] [--yes]` | explicit role-id migration: backup, lock, package + ledger move, `POST /api/roles/{old}/rename`, rollback on failure; `osp role-rename` delegates here |
| `serve` / `stop` | start (writes `.osp/role-server.pid`) / shut down (`POST /api/shutdown` or PID kill) |
| `request` / `requests` | create a pending commit request / list requests by status, role, and `--session` |
| `approve` / `reject` | the only commit path (exact files, re-checked tree) / mark rejected with no git action |
| `log` | append a work log (carrying `--session`) to SQLite and `roles/<id>/worklog.jsonl` |

API highlights: `GET /api/roles`, `GET /api/roles/{id}/activation`, `POST /api/roles/sync`, `POST /api/roles/{old_id}/rename` (`{new_id, dry_run}`; one transaction moves menus, logs, and requests and records `role_events`; `workflow_runs` is frozen and untouched), `GET|POST /api/worklogs` (lists accept `?session=`), `POST /api/commits/requests` + `approve|reject` (content-snapshot gate; a changed tree returns 409 `TREE_CHANGED`), `GET /api/commits/requests` + `/{id}` (lists accept `?session=`), `POST /api/modules/refresh` + `GET /api/modules`. The console (M2) reads these same endpoints. The commit gate runs only `git add -- <files>`, `git commit -m`, and `git rev-parse HEAD` — never push/reset/checkout/`--no-verify`.

`GET /` serves the compiled console (M2): **Roles** (profiles + activation), **Work logs** (list + constellation), **Modules** (community graph + refresh). Build it with `cd console && npm install && npm run build`; `tsc` only, no framework or bundler. The default port is 6677 because Chromium blocks 6666 as an IRC unsafe port.

### Workflow governance and the `session` contract

`/osp-workflow` starts the server when it is down, syncs the packages, confirms a cast of 1–4 roles (loading or creating them), sets a `session` label, and exports each role blueprint (`load --prompt`) for Orca or manual host execution. OSP does not dispatch roles and owns no run lifecycle.

- **Session:** free-form text — conventionally the active Spec path (`docs/specs/<file>.md`) or `task:<slug>` for T-small. It is stored on work logs and commit requests, mirrored into `worklog.jsonl`, and accepted by `GET /api/worklogs?session=...` and `GET /api/commits/requests?session=...`. Empty is allowed for ad-hoc logs.
- **Gate:** each role submits `request --session "<session>"`; the main agent reviews the evidence and either `approve`s (the server commits exactly the listed files) or `reject`s (no git action), then writes the work log with `log --session`. The server is stopped only on the user's consent.
- `workflow_runs` and the `run_id` columns remain readable frozen history; no new row is written.

### Role lifecycle (display rename vs id)

- `[role].id` and `roles/<id>/` are fixed by hand and must match. `name`, `title`, `icon`, `role`, `identity`, `communication_style`, and `principles` are display/persona fields and may change in place.
- Display rename: edit `roles/<id>/role.toml`, keep the id, then `osp sync` (installed) or `node scripts/roleloader.mjs sync` (repo); verify with `osp load <id> --json` / `node ... load <id> --json`. Work logs follow `role_id`, render the current name, and are never migrated for a display rename.
- New role: `osp new` / `node scripts/roleloader.mjs new`, fill the package, `sync`; it starts with zero logs and inherits nothing.
- Removing a package makes `sync` mark it `active = 0`; its logs remain queryable by the old id, but the role disappears from the list. Delete+create is not a rename.
- Id migration: `osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]` or repo `node scripts/roleloader.mjs rename-role ...`. It backs up `roles/<old>` and `.osp/roles/<old>` to `.osp/migrations/<timestamp>-<old>/`, takes `.osp/roles.migration.lock`, moves the package and ledger, rewrites `[role].id` and `SKILL.md`, and calls `POST /api/roles/{old}/rename`; a failed DB call restores the files. The server moves menus, work logs, and commit requests, deletes the old row, and records `role_events` `id_rename` in one transaction; `workflow_runs` is frozen and untouched. Project roles only (runtime roles 409); invalid/same id 400, unknown old 404, existing target 409; no aliases — the old id 404s. Commit the moved files through the normal gate (ADR 2026-11-03-role-identity-and-rename, plan `docs/plans/2026-11-03-role-id-migration.md`).

## Machine runtime + multi-project installer (M5)

M1–M4 assumed one project root and the current working directory. M5 separates a **machine-level runtime** from **project data** and lets one server instance serve many projects (ADR 2026-10-28-machine-runtime-multi-project).

- **Runtime** (custom `--runtime-dir`; default `%LOCALAPPDATA%\osp` / `~/.local/share/osp`): `server/`, `console/dist/`, `skills/`, `rules/`, default `roles/`, `templates/`, runtime `scripts/`, `cli/`, `.venv/`, `runtime.json` `{version, port, python}`, and `projects.json` — the registry `{version, projects:[{id, name, root, added_at}]}`. The runtime holds code and the environment only.
- **Project**: only `.trae/hooks.json`, `.osp/config.json` `{project_id, runtime_dir}`, the installer manifest `.osp/install.json`, and the marked `.gitignore` block — no `roles/`, no `scripts/`, no `.trae/{commands,skills,rules,templates}`. Runtime roles are indexed as the baseline and a project `roles/` overrides the same id; work logs (`.osp/roles/<id>/worklog.jsonl`), board, and runs stay in the project and in git.
- **One instance, many projects.** `GET|POST|DELETE /api/projects` manages the registry; every business route takes `?project=<id>`, resolved as `OSP_PROJECT` → the sole project → 400 `PROJECT_REQUIRED`. `runtime.json` is the only port authority and each project has its own SQLite DB, rebuilt by `roleloader sync` if deleted.
- **Project id** = directory-name slug; collisions append `-2`, `-3`; no hashing.
- **CLI:** `roleloader --project <id|path>` resolves the project (`--project` → `OSP_PROJECT` → `./.osp/config.json` → dev-mode `cwd`); machine-mode `serve` starts `<runtime>/.venv` `python -m server` and reuses a healthy instance, `status` prints the runtime directory, port, and project count, and every verb (sync, board, request, log) acts on the selected project.
- **Install:** `python scripts/osp_install.py` (standard library only) with `--target`, `--runtime-dir`, `--port`, `--python`, `--agent`, `--agent-home`, `--no-agent-plugin`, `--no-venv`, `--no-hooks`, `--force`, `--dry-run`, `--upgrade`, `--uninstall-project`, `--json`. It copies the runtime, builds the venv (uv or pip), merges `.trae/hooks.json` (backup kept, literal `osp hook` on every OSP event, user entries preserved), writes the config plus a marked `.gitignore` block and `.osp/install.json`, registers the project, then runs the real `osp hook` from a temp cwd with a SessionStart payload — exit 0 plus `[OSP]` output is required, and an unresolvable `osp` fails loudly with restart/PATH guidance. `--agent trae` also installs the user-level plugin at `<agent-home>/old-school-programming/0.2.1` (`.success` included); `--no-agent-plugin` skips it and `--agent-home` overrides the registry root. Reinstall removes only files listed in the previous `.osp/install.json` plus old same-name plugin version directories; `roles/` is kept as user data.
- **Dev mode** is unchanged: no `.osp/config.json` → `cwd`, `create_app(root=...)`, single root; this repo and its tests need no configuration.
- **Console** gains a project selector; the choice persists in `localStorage.osp_project` and every request carries `?project`.
- **Hosts:** Trae only today; `--agent` defaults to `trae`, and the user-level plugin install remains the existing adapter seam for possible future hosts. `install.json.agent` records the choice. An unknown agent exits 2 and reports `available: trae`; no other host or generic adapter layer is implemented.
- **Docker:** feasible with boundaries (server, console, and commit gate in the container; hooks and host execution outside; host↔container path mapping for multiple projects; still `127.0.0.1`), deferred to M7/future and not implemented.

## Windows installer + `osp` CLI (M6)

M5 still needed Python, Node, uv, and a checkout. M6 packages the machine runtime as a per-user Windows installer and adds one `osp` command (ADR [2026-10-28-windows-installer-and-osp-cli](adr/2026-10-28-windows-installer-and-osp-cli.md)).

- **Build:** `python scripts/build_installer.py` stages `build/payload/` and produces `build/osp-setup.exe` (PyInstaller one-file, tkinter wizard). `--skip-download` reuses cached downloads, `--no-exe` stages only, and `--silent --dir <tmp> --no-path` is the headless test mode. `build/` is gitignored and nothing under it is committed.
- **Install:** per-user, no admin; default `%LOCALAPPDATA%\Programs\OSP`, user-chosen. The install directory is the machine runtime root (M5's `--runtime-dir`): `server/`, `console/dist/`, `skills/`, `rules/`, `roles/`, `templates/`, `scripts/`, `cli/`, `.venv/`, `runtime.json`, and `projects.json`, plus `payload/`, `bin/`, and an uninstaller (no `.trae/` — the project owns that).
- **Offline payload:** bundled Python 3.12, `uv.exe`, portable `node.exe` + licenses, and vendored fastapi/uvicorn. The installer runs `uv venv --python <bundled python>` and copies the vendored packages; no network at install time (build-time downloads happen once).
- **PATH and shims:** `<install>\bin` is appended to `HKCU\Environment\Path` exactly once (`--no-path` skips it); `bin\osp.cmd` runs the install `.venv` Python on `cli/osp.py` and works from any cwd; `bin\python.cmd` shims the bundled Python for project hooks; `bin\node.exe` runs roleloader anywhere.
- **CLI:** `osp install <project> [--agent trae] [--agent-home DIR] [--no-agent-plugin] [--no-hooks]` (wires `.trae/hooks.json` with merged `osp hook` entries + backup, `.osp/config.json`, registry, user-level plugin), `osp version` (prints exactly `OSP 0.2.1` without contacting the role server; no `osp --version` alias), `osp hook` (runtime dispatcher, always exit 0), `osp serve`, `osp status`, `osp stop`, `osp projects`, plus `roles|board|board-add|board-move|request|requests|approve|reject|log` delegated to the bundled `roleloader.mjs`.
- **Upgrade caveat:** an older runtime already on PATH (such as `D:\Software\OSP` on this machine) has no `hook` verb, so post-deploy verification fails loudly. Upgrade or reinstall the runtime first, open a fresh terminal, then rerun `osp install`.
- **Uninstall:** removes the install tree, the PATH entry, and the HKCU uninstall key; keeps `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/`.
- **Boundaries:** Windows-only; no code signing, auto-update, MSI/WiX, install-time network, or other hosts. Docker remains M7/future.

## Write-back

When a task finishes, run the Spec's Write-back check: new decision → ADR; conventions/architecture changed → TRD; project structure changed → re-run `python scripts/osp_init.py` to refresh the digest.
