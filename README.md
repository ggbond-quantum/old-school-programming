# OSP — Old-School Programming

> 质疑古法编程，理解古法编程，超越古法编程
>
> *Question the old school. Understand the old school. Transcend the old school.*

OSP is a Trae plugin that constrains how AI writes code: beginners can see what the AI is doing at every step, machine gates block unauthorized initiative, and an evidence gate defines what "done" means.

For two audiences: **programming beginners** lost in vibe coding, and **newcomers to software development** accumulating tech debt through wish-driven coding.

## Install

OSP installs once per machine, then wires each project you want it in. Trae is the only supported host today. The installed CLI accepts `osp install <project> [--agent trae]`, defaults to Trae when the option is omitted, and rejects unsupported agent names.

### Windows installer (recommended, no prerequisites)

1. **Build `osp-setup.exe`** (Windows; build-time network allowed once):

   ```bash
   python scripts/build_installer.py                  # -> build/osp-setup.exe
   python scripts/build_installer.py --skip-download  # reuse cached downloads
   python scripts/build_installer.py --no-exe         # stage build/payload/ only
   ```

   `build/` is gitignored — the exe, payload, caches, and PyInstaller work directories are never committed.

2. **Double-click `build\osp-setup.exe`.** It runs per-user without admin, defaults to `%LOCALAPPDATA%\Programs\OSP`, and lets you choose the directory. The install directory *is* the machine runtime: `server/`, `console/dist/`, `roles/`, `templates/`, `scripts/`, `.venv/`, `runtime.json`, `projects.json`, plus `payload/`, `cli/osp.py`, `bin/`, and an uninstaller. The exe ships no Trae plugin (`.trae/` is installed separately by the Trae channel). The payload is fully offline — bundled Python 3.12, `uv.exe`, portable `node.exe` with licenses, and vendored fastapi/uvicorn. The installer copies the payload first, then creates `.venv` with `uv venv --clear` and copies the vendored packages, so it never uses the network. Reinstall backs up the complete existing tree to a same-parent `.osp-install-*` workspace, cleans and copies only managed payload files in place without renaming the install root, recreates `.venv` in that real root with `uv venv --clear`, refreshes managed Node/uv fallbacks, and restores the complete backup on failure; the workspace is removed after success or successful recovery. Stale dependencies do not survive, while `projects.json` and project/user data do; the existing custom port is retained unless explicitly replaced.

3. **Use `osp` from any directory.** The installer appends `<install>\bin` to your user `PATH` exactly once (`--no-path` skips it):

   ```bash
   osp install C:\work\my-app   # wire data/config/scripts only (no plugin): roles seed, .osp/config.json, thin scripts
   osp serve --data C:\work\my-app   # one server instance, this project is the default data root
   osp serve                    # or serve every registered project (no default data root)
   osp status                   # runtime directory, port, project count (works from any cwd)
   osp projects                 # registry entries
   osp version                  # print the shipped version without contacting the role server
   osp roles                  # role package list (delegates to roleloader)
   osp role-rename architect win --dry-run   # preview an explicit role-id migration
   osp board                    # .osp/kanban.md rows + counts
   osp approve 7                # commit gate
   osp stop                     # POST /api/shutdown
   ```

   `osp version` prints exactly `OSP 0.2.1`; it is an offline command, and no `osp --version` alias is provided.

   Project data lives in the project you pass to `osp install` / `osp serve --data`: role packages in `<project>\roles\`, the index in `<project>\.osp\roles.db`, work logs in `<project>\.osp\roles\<id>\worklog.jsonl`, and the board in `<project>\.osp\kanban.md`. The install directory only holds code, the bundled runtime, and the project registry. Install the Trae plugin separately into the project's `.trae/` through the Trae channel, then run `osp install`.

   `osp` delegates `roles|role-rename|board|board-add|board-move|request|requests|approve|reject|log` to the bundled `roleloader.mjs`. `bin\python.cmd` shims the bundled Python so project hooks (`python scripts/osp_hook.py`) work with no system Python, and `bin\node.exe` keeps roleloader usable anywhere. Uninstall removes the install tree, the PATH entry, and the HKCU uninstall key; project `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/` stay. Headless test install: `build\osp-setup.exe --silent --dir %TEMP%\osp-test --no-path`.

### From a repo checkout (developers)

1. **Install the machine runtime** (once, or to upgrade):

   ```bash
   python scripts/osp_install.py --runtime-dir "%LOCALAPPDATA%\osp"   # default; ~/.local/share/osp on POSIX
   ```

   The runtime directory holds `server/`, `console/dist/`, the default `roles/`, `templates/`, runtime `scripts/`, `.venv/`, `runtime.json` (`version`, `port`, `python`), and `projects.json` (the registry). One server instance serves every registered project on one port. The M6 installer produces this same layout at its chosen install directory.

2. **Install OSP into a project** (run from this repo):

   ```bash
   python scripts/osp_install.py --target <project-dir>
   ```

   It copies `.trae/` and the thin `scripts/` (`osp_hook.py`, `roleloader.mjs`), seeds `roles/`, writes `.osp/config.json`, merges `hooks.json` (an existing file is backed up first), appends a marked `.gitignore` block, writes `.osp/install.json`, starts or reuses the server, and registers the project — `GET /api/projects` lists it.

Options: `--target`, `--runtime-dir`, `--port`, `--python`, `--host trae`, `--no-venv`, `--no-hooks`, `--force`, `--dry-run`, `--upgrade`, `--uninstall-project`, `--json`. `--upgrade` refuses to overwrite files you edited unless `--force`; `--uninstall-project` removes the installed files and keeps `roles/`, `docs/`, and `.osp/kanban.md`; `--no-venv` covers offline and test installs.

### Then, in either case

- **Enable hooks** in Trae: Settings > Hooks > Configuration > Project > Enable.
- **Run mode**: Settings > Hooks > Run mode = **Run locally automatically** (the hook writes `.osp/` state files; sandbox mode may block that).
- **Restart the session.** Project rules (`.trae/rules/osp-core.md`) and the skill (`.trae/skills/`) load automatically.

**This repo needs no installer:** dev mode is unchanged — a repository without `.osp/config.json` runs `roleloader` and the server from the current directory, exactly as before.

**Docker** is not shipped. A container is feasible with boundaries — it runs the server, console, and commit gate, while hooks and host execution stay outside, and multiple projects need host↔container path mapping — tracked as M7/future; M6 delivers the Windows installer (ADR [2026-10-28-machine-runtime-multi-project](docs/adr/2026-10-28-machine-runtime-multi-project.md)).

## Skills

The 11 former slash commands now ship as skills under `skills/`; invoke them by name. Trae reads the plugin shape, and Claude Code and Codex read the same `SKILL.md` files.

```
osp-init      Initialize: .osp/ state directory + distilled git summary + directory-level module graph (mermaid) + honest receipt
osp-status    Inspect anytime: three-line status (doing / just did / next) + mode + recent block previews
osp-why       Explanation channel: ask for a restatement; explains reason codes and how to resolve blocks
osp-arm       Switch enforcement: OBSERVING (default, record-only) ⇄ ARMED (machine-enforced)
osp-doc       Scaffold durable project docs (Plan / ADR / Spec / PRD / TRD) from canonical templates, date-named
osp-workflow  Run a requirement or bug end-to-end: intent mining → docs → build → write-back; bootstraps .osp/plan.md (activates the evidence gate)
osp-bootstrap Distill setup into .osp/bootstrap/contract.md — install/verify steps from README/manifests/CI; verifies really executed; failures → repair loop (budget 5 → BLOCKED)
osp-graph     Import-graph decomposition (L0.5): AST imports → Louvain communities → PageRank hubs → mermaid + .dot with module purposes; agent/CI config dirs excluded (regenerable, gitignored)
osp-board     Cross-session task pool (.osp/kanban.md, committed): add/move/list; a done move is hard-gated on the row's Spec criteria all checked
osp-eval      Module evaluation (L0.5): MQ/TurboMQ on the recovered and reference partitions + MoJoFM distance; JSON reference preferred, directory fallback
roleloader    Load or create roles from `roles/` and drive the local role server (one instance, many projects; `--project` selects one): status/sync/list/load/new/serve/stop
```

**Recommended rhythm**: work in OBSERVING for a few rounds, check that the would_block previews in `osp-status` match expectations, then switch to ARMED via `osp-arm`.

## Native capability routing

OSP governs process, not domain knowledge. `python scripts/osp_init.py` (or `python scripts/osp_capabilities.py`) scans the project and Trae home for skills, plugins, MCP servers, and common CLIs, then writes `.osp/capabilities.md` — a filesystem/config scan only, no network. The table maps 12 capability domains (references, NVIDIA, browser, deployment, design, office docs, security, web research, issue trackers, media, code intelligence, other MCP) to the available source and the handoff trigger.

- The `osp-workflow` skill routes before exporting a role blueprint: it reads the table, builds the required/optional capability lists, and blocks with `BLOCKED: missing <capability>` when a required domain is unavailable.
- Every role card starts with a `## Preflight (required)` that re-checks the required list and runs the grill check; an unanswerable check returns `ROUTING_GAP`.
- The domain-overlapping skills (`osp-deep-recon`, `osp-code-review`, `osp-ux`, `osp-qa-generate-e2e-tests`, `osp-architecture`, `osp-prd`, `osp-product-brief`, `osp-brainstorming`) carry a `## Handoff` section naming the native tool they hand off to.

## Block reason codes

| Code | Meaning |
|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you didn't ask for (defensive extra work) |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary |
| OSP_EVIDENCE_GATE | "Done" declared with unchecked completion criteria (bounced back by the Stop hook in ARMED) |

## Architecture (MVP = report Phase 0 + init L0)

The repo root holds the **canonical package source**; `.trae/` is the deployed instance for this repo's own dogfooding. `python scripts/osp_install.py` (M5, standard library only) installs a machine-level runtime at a custom `--runtime-dir` and wires each project from these root copies — `.trae/`, a thin `scripts/`, a seeded `roles/`, and `.osp/config.json`; one server instance then serves every registered project. M6 wraps the same runtime in a per-user `build/osp-setup.exe` installer with an offline payload and an `osp` CLI (ADR [2026-10-28-windows-installer-and-osp-cli](docs/adr/2026-10-28-windows-installer-and-osp-cli.md)); `build/` is regenerable and untracked. `--host` and `install.json.host` are the adapter seam for other agents, and npm distribution (`npx osp install`) remains a later channel — the same single-source/multi-host model as [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD).

```
rules/osp-core.md                    # canonical: always-on standing orders (advisory, word-budgeted)
skills/old-school-programming/       # canonical: the full old-school skill (When / How / What)
roles/<id>/                          # canonical: role packages — role.toml (persona + menu) + SKILL.md + worklog.jsonl
skills/osp-*/                        # canonical: 29 osp-* skills (19 ported workflow + arm, board, bootstrap, doc, eval, graph, init, status, why, workflow)
skills/roleloader/                   # canonical: the roleloader skill (role server + commit gate; formerly a command)
plugin/                              # generated package (never committed): .trae-plugin + .claude-plugin manifests, skills/, roles/, templates/, rules/, scripts/, hooks/, assets/osp.svg, AGENTS.md, README.md
templates/                           # canonical: doc templates (Plan / ADR / Spec / PRD / TRD), word-budgeted
scripts/
├── osp_hook.py                      # hook single-entry dispatcher (OBSERVING→ARMED, reason codes, honest degradation)
├── osp_init.py                      # init L0: zero-dependency git distill + structure + mermaid + receipt
├── osp_bootstrap.py                 # bootstrap L0: extract → plan → verify → contract (.osp/bootstrap/)
├── osp_graph.py                     # graph L0.5: extract → Louvain → PageRank → mermaid/DOT (.osp/context/graphs/)
├── osp_eval.py                      # eval L0.5: MQ/TurboMQ + MoJoFM report (.osp/context/metrics/)
├── osp_install.py                   # install M5: machine runtime + project wiring (stdlib only)
├── osp_package.py                   # package: build plugin/ (Trae + Claude Code manifests, full payload) + install to the local registry
└── roleloader.mjs                   # role CLI (Node, built-in modules only): status/sync/list/load/new/rename-role/serve/stop; --project + machine mode
server/                              # role server (FastAPI + stdlib sqlite3): db / roles / worklogs / commits / modules
console/                             # TypeScript console (M2): profiles, work-log list + constellation, module graph
tests/                               # pytest (API/DB/commit gate/modules) + node:test (roleloader)
.trae/                               # deployed instance (dogfooding): hooks.json wiring + copies of the above
.osp/                                # runtime state (files are truth; state/ledger not committed)
└── context/                         # digest committed; graphs/ (import graph) + metrics/ (module evaluation) regenerable, gitignored
docs/                                # durable project docs: plans/ adr/ specs/ prd/ trd/ (+ README with the doc map)
evals/                               # executable policy cases + three-arm methodology + claim gate
```

## Role server + roleloader (M1)

Roles are packages under `roles/<id>/`: `role.toml` (persona, communication style, principles, menu), `SKILL.md` (activation and menu behavior), and an append-only `worklog.jsonl`. Ten packages ship today — six BMAD-derived personas (`b-analyst`, `architect`, `builder`, `dev`, `pm`, `ux-designer`) plus four OSP stage roles (`r-analyst`, `osp-architect`, `engineer`, `reviewer`). Every menu action points at a local skill under `skills/osp-*/` (29 `osp-*` skills).

```bash
node scripts/roleloader.mjs serve                 # start the local server on 127.0.0.1:6677
node scripts/roleloader.mjs sync                  # index roles/*/role.toml → 10 roles, 0 errors
node scripts/roleloader.mjs load architect --prompt   # profile + SKILL.md + 5 logs + 5 ADRs + context
node scripts/roleloader.mjs new reviewer-qa --name "..." --title "..." --icon "🔍"
node scripts/roleloader.mjs rename-role architect win --dry-run   # plan; apply with --yes
node scripts/roleloader.mjs board                 # board rows + counts from .osp/kanban.md
node scripts/roleloader.mjs board-add "task" --spec docs/specs/<file>.md
node scripts/roleloader.mjs board-move K6 done    # refused with the missing Spec criteria + exit 1
node scripts/roleloader.mjs request --role dev --session docs/specs/<file>.md --task "..." --message "..." --files "a,b"
node scripts/roleloader.mjs log --role dev --session docs/specs/<file>.md --summary "..." --files "a,b" --commit <hash>
node scripts/roleloader.mjs stop                  # or POST /api/shutdown
```

`board`, `board-add`, and `board-move` are local file operations: the CLI shells out to `python scripts/osp_board.py` with `TRAE_PROJECT_DIR=<project root>`, so no server is required. `request` and `log` take `--session` — free-form text (the active Spec path, or `task:<slug>`) that groups requests and logs without a run lifecycle; `workflow_runs` and the `run_id` columns are frozen history.

The server is FastAPI + uvicorn over stdlib SQLite (`.osp/roles.db`, WAL + foreign keys). It stores role profiles, per-role work logs (mirrored to `worklog.jsonl`), the commit-request gate, and module-graph snapshots; the database is a rebuildable index, the files are canonical. `OSP_ROLE_PORT` and `OSP_ROLE_DB` override the port and database path, keeping the process container-ready for later Docker packaging. `POST /api/modules/refresh` reuses `scripts/osp_graph.py` (imports → Louvain → PageRank) and `POST /api/commits/requests` → `approve` runs only `git add -- <files>`, `git commit -m <message> -- <files>`, and `git rev-parse HEAD`.

It also has a machine mode (M5): with a runtime installed, one server instance reads `<runtime>/projects.json` and serves every registered project on one port. `GET|POST|DELETE /api/projects` manages the registry, every business route takes `?project=<id>` (`OSP_PROJECT` → the sole project → 400 `PROJECT_REQUIRED`), `runtime.json` is the only port authority, and each project keeps its own `.osp/roles.db` — delete it and `roleloader sync` rebuilds it. `roleloader --project <id>` selects a project and `status` reports the runtime directory, port, and project count. A repository without `.osp/config.json` keeps the single-root dev mode.

`/osp-workflow` starts the server when needed, confirms a 1–4 role cast, picks a `session` label, exports each role blueprint (`load --prompt`) for Orca or manual host execution, gates every commit through the main agent with `request --session`, writes the work log with `--session`, and stops the server only on consent. OSP does not dispatch roles or own a run lifecycle.

### Role lifecycle (display rename vs id)

- `[role].id` and the folder `roles/<id>/` are fixed by hand and must match. A supported id change is the separate, explicit migration below, never a hand edit.
- **Display rename** (Winston → Win): edit `[role].name` (optionally `title`, `icon`, persona fields) in `roles/architect/role.toml`, keep `id = "architect"`, then `osp sync` (installed) or `node scripts/roleloader.mjs sync` (repo checkout). Verify with `osp load architect --json` or `node scripts/roleloader.mjs load architect --json`. Work logs stay attached by `role_id` and render the current name; no migration runs.
- **New role:** `osp new <id> --name "<Name>" --title "<Title>" --icon "<icon>"` (installed) or `node scripts/roleloader.mjs new ...`, fill the package, then `sync`. The new role starts with zero work logs; it does not inherit another role's history.
- **Deleting a package is retirement, not rename:** the next `sync` marks the row `active = 0`; its logs remain queryable by the old `role_id` but the role disappears from the list. Never delete+create to rename.
- **Role-id migration (rare, explicit):** `osp role-rename <old-id> <new-id> [--project <id|path>] [--dry-run] [--yes]` (installed) or `node scripts/roleloader.mjs rename-role <old-id> <new-id> ...` (repo checkout). `--dry-run` prints the plan and per-table counts and changes nothing; a real run needs `--yes`. The CLI backs up `roles/<old>` and `.osp/roles/<old>` to `.osp/migrations/<timestamp>-<old>/`, takes `.osp/roles.migration.lock`, moves the package and ledger (`git mv` or rename), rewrites `[role].id` and `SKILL.md` references, and calls `POST /api/roles/{old}/rename`; if the call fails it restores the files. The server moves menus, work logs, and commit requests, deletes the old row, and records a `role_events` `id_rename` row in one transaction; `workflow_runs` is frozen history and is not touched. Project roles only (runtime roles 409); invalid/same id 400, unknown old 404, existing target 409; no aliases, so the old id 404s and historical logs show the new id. The migration leaves the commit to the normal request/approve gate.

The board is file-based: `.osp/kanban.md` is canonical, `scripts/osp_board.py` (behind `osp board*`) reads and mutates it, and a done move is hard-gated on the row's Spec criteria. Board mutations are never auto-committed — they pass through the commit gate. There is no board HTTP API.

## Console (M2)

`console/` is a read-only TypeScript console compiled by `tsc` (no framework, no bundler) and served by the role server at `http://127.0.0.1:6677/`.

```bash
cd console
npm install
npm run build        # src/*.ts -> dist/*.js, copies index.html + styles.css
cd ..
node scripts/roleloader.mjs serve
```

Views: **Roles** (10 cards plus the activation bundle), **Work logs** (list and constellation: role hubs, role/file/date links, pan/zoom/hover/click), **Modules** (community hulls, connected-hub purposes, directed import arrows, isolated list, search, refresh). A topbar project selector switches projects (M5): the choice persists in `localStorage` and every API call carries `?project=<id>`, so all three views follow the selected project; an empty registry shows a "run the installer first" state. The console is read-only except project selection; "Refresh analysis" (`POST /api/modules/refresh`) stays uncommitted until a commit request is approved. The board is not a console view — it lives in `.osp/kanban.md`. Port 6677 replaces the originally requested 6666 because Chromium blocks 6666 as an IRC unsafe port; `OSP_ROLE_PORT` still overrides it.

Design sources: [docs/research/feasibility-study.md](docs/research/feasibility-study.md) (dual-thread cross-validated feasibility study) and [docs/intent/](docs/intent) (intent docs; repo.md is the verified edition).

## Evaluation

```
python evals/run_evals.py
```

Passing counts only prove the rules are correctly encoded; the three-arm methodology and claim gate for constraint effectiveness live in [evals/README.md](evals/README.md).

## Roadmap (see "Evolution path" in the feasibility study)

- **Phase 0 (this MVP)**: old-school SKILL + quality-gate HOOK + init L0 + evaluation
- **Phase 1**: document infrastructure — Plan / PRD / TRD / Spec / ADR mechanisms + canonical templates + `/osp-doc` scaffolding + size tiers (docs-first evolution path, per ADR 2026-10-22)
- **Phase 2**: user-to-development workflow, single-agent serial with role cards (analyst / architect / engineer / reviewer, read per stage; requirement line: intent mining → PRD → Spec; bug line: tests → red-green → write-back to ADR/Spec)
- **Phase 3 (bootstrap delivered 2026-10-22)**: Bootstrap contract under `.osp/bootstrap/` via `/osp-bootstrap`; L0.5 import-graph decomposition delivered 2026-10-23 via `/osp-graph` (TDD); L0.5 module evaluation (MQ/TurboMQ/MoJoFM) delivered 2026-10-23 via `/osp-eval` (TDD); init L1 (archex dependency-graph seam; WSL on Windows) still open
- **Phase 4 (kanban delivered 2026-10-23)**: file-based kanban via `/osp-board` — durable `.osp/kanban.md`, done moves gated on Spec criteria; Phase 5+: controlled multi-agent (workflow upgrades to parallel doc-line roles, kanban gains claiming/custody) → self-evolution flywheel → standalone panel
- **Role system (M1 delivered 2026-10-27)**: 10 role packages + 29 local `osp-*` skills, SQLite store + FastAPI server on 6677, `roleloader` CLI (sync/load/new/serve/stop), activation bundle, dual work log (DB + JSONL), content-snapshot commit gate, module snapshots; M2 TypeScript console (profiles, work-log list + constellation, module graph) follows, while Docker packaging stays deferred
- **Role system (M2 delivered 2026-10-27)**: read-only TypeScript console served at `/` — role profiles, work-log list, constellation (role/file/date links, deterministic layout, pan/zoom/hover), module graph (community hulls, hub purposes, directed imports, isolated list, refresh); `tsc` only, no framework or bundler
- **Role system (M3, retired 2026-12-01)**: the OSP dispatch loop — `run-start`/`run-close`, `server/runs.py`, `/api/runs*`, and sequential one-sub-agent-per-role dispatch — was removed by ADR [2026-12-01-osp-scope-after-orca](docs/adr/2026-12-01-osp-scope-after-orca.md); Orca owns execution, and OSP keeps the role blueprint export, commit gate, and work logs with a `session` label
- **Role system (M4, retired 2026-12-01)**: the server-side kanban (`server/board.py`, `/api/board*`) and the console Board tab were removed by the same ADR; the file-based board (`.osp/kanban.md`, `scripts/osp_board.py`, `osp board*`) and its Spec-bound done-gate remain
- **Role system (M5)**: machine runtime + multi-project installer — one runtime at a custom `--runtime-dir` (`runtime.json`, `projects.json`), per-project `.osp/roles.db` and `.osp/config.json`, one server instance serving many projects through `?project`, the stdlib `scripts/osp_install.py` (hooks merge with backup, roles seed, manifest, upgrade/uninstall), `roleloader --project`, and a console project selector; Trae is the only host and Docker is deferred to M7/future
- **Role system (M6)**: Windows installer + `osp` CLI — per-user `build/osp-setup.exe` (PyInstaller one-file + tkinter wizard, offline payload with bundled Python/uv/Node/vendored packages), `osp install/serve/status/stop/projects` plus roleloader delegation, an idempotent HKCU PATH entry, and a clean uninstall that keeps project data; `build/` stays gitignored
- **Distribution (when Phase 1 validates)**: npm package with an interactive installer (`npx osp install`) + the skills CLI channel (`npx skills add`) + Claude Code / Codex plugin marketplaces — four channels, one canonical source
