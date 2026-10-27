# OSP — Old-School Programming

> 质疑古法编程，理解古法编程，超越古法编程
>
> *Question the old school. Understand the old school. Transcend the old school.*

OSP is a Trae plugin that constrains how AI writes code: beginners can see what the AI is doing at every step, machine gates block unauthorized initiative, and an evidence gate defines what "done" means.

For two audiences: **programming beginners** lost in vibe coding, and **newcomers to software development** accumulating tech debt through wish-driven coding.

## Install (Trae, project-level)

1. **Enable hooks**: Settings > Hooks > Configuration > Project > Enable (this repo ships `.trae/hooks.json`).
2. **Run mode**: Settings > Hooks > Run mode = **Run locally automatically** (the hook writes `.osp/` state files; sandbox mode may block that).
3. Takes effect after restarting the session. Project rules (`.trae/rules/osp-core.md`) and the skill (`.trae/skills/`) load automatically.

## Usage

```
/osp-init     Initialize: .osp/ state directory + distilled git summary + directory-level module graph (mermaid) + honest receipt
/osp-status   Inspect anytime: three-line status (doing / just did / next) + mode + recent block previews
/osp-why      Explanation channel: ask for a restatement; explains reason codes and how to resolve blocks
/osp-arm      Switch enforcement: OBSERVING (default, record-only) ⇄ ARMED (machine-enforced)
/osp-doc      Scaffold durable project docs (Plan / ADR / Spec / PRD / TRD) from canonical templates, date-named
/osp-workflow Run a requirement or bug end-to-end: intent mining → docs → build → write-back; bootstraps .osp/plan.md (activates the evidence gate)
/osp-bootstrap Distill setup into .osp/bootstrap/contract.md — install/verify steps from README/manifests/CI; verifies really executed; failures → repair loop (budget 5 → BLOCKED)
/osp-graph    Import-graph decomposition (L0.5): AST imports → Louvain communities → PageRank hubs → mermaid + .dot with module purposes; agent/CI config dirs excluded (regenerable, gitignored)
/osp-board    Cross-session task pool (.osp/kanban.md, committed): add/move/list; a done move is hard-gated on the row's Spec criteria all checked
/osp-eval     Module evaluation (L0.5): MQ/TurboMQ on the recovered and reference partitions + MoJoFM distance; JSON reference preferred, directory fallback
/roleloader   Load or create roles from `roles/` and drive the local role server (port 6677): status/sync/list/load/new/serve/stop
```

**Recommended rhythm**: work in OBSERVING for a few rounds, check that the would_block previews in `/osp-status` match expectations, then switch to ARMED via `/osp-arm`.

## Block reason codes

| Code | Meaning |
|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you didn't ask for (defensive extra work) |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary |
| OSP_EVIDENCE_GATE | "Done" declared with unchecked completion criteria (bounced back by the Stop hook in ARMED) |

## Architecture (MVP = report Phase 0 + init L0)

The repo root holds the **canonical package source**; `.trae/` is the deployed instance for this repo's own dogfooding. A future `npx osp install` (BMAD-style installer) will generate host deployments from the root copies — the same single-source/multi-host model as [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD).

```
rules/osp-core.md                    # canonical: always-on standing orders (advisory, word-budgeted)
skills/old-school-programming/       # canonical: the full old-school skill (When / How / What)
roles/<id>/                          # canonical: role packages — role.toml (persona + menu) + SKILL.md + worklog.jsonl
skills/osp-*/                        # canonical: 19 ported workflow skills (research, PRD, architecture, build, review, UX, shared tools)
commands/                            # canonical: /osp-init /osp-status /osp-why /osp-arm /osp-doc /osp-workflow /osp-bootstrap /osp-graph /osp-eval /osp-board /roleloader
templates/                           # canonical: doc templates (Plan / ADR / Spec / PRD / TRD), word-budgeted
scripts/
├── osp_hook.py                      # hook single-entry dispatcher (OBSERVING→ARMED, reason codes, honest degradation)
├── osp_init.py                      # init L0: zero-dependency git distill + structure + mermaid + receipt
├── osp_bootstrap.py                 # bootstrap L0: extract → plan → verify → contract (.osp/bootstrap/)
├── osp_graph.py                     # graph L0.5: extract → Louvain → PageRank → mermaid/DOT (.osp/context/graphs/)
├── osp_eval.py                      # eval L0.5: MQ/TurboMQ + MoJoFM report (.osp/context/metrics/)
└── roleloader.mjs                   # role CLI: status/sync/list/load/new/serve/stop (Node, built-in modules only)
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

Roles are packages under `roles/<id>/`: `role.toml` (persona, communication style, principles, menu), `SKILL.md` (activation and menu behavior), and an append-only `worklog.jsonl`. Ten packages ship today — six BMAD-derived personas (`analyst`, `architect`, `builder`, `dev`, `pm`, `ux-designer`) plus four OSP stage roles (`osp-analyst`, `osp-architect`, `engineer`, `reviewer`). Every menu action points at a local skill under `skills/osp-*/` (19 ported skills).

```bash
node scripts/roleloader.mjs serve                 # start the local server on 127.0.0.1:6677
node scripts/roleloader.mjs sync                  # index roles/*/role.toml → 10 roles, 0 errors
node scripts/roleloader.mjs load architect --prompt   # profile + SKILL.md + 5 logs + 5 ADRs + context
node scripts/roleloader.mjs new reviewer-qa --name "..." --title "..." --icon "🔍"
node scripts/roleloader.mjs board                 # board rows + counts from .osp/kanban.md
node scripts/roleloader.mjs board-add "task" --spec docs/specs/<file>.md
node scripts/roleloader.mjs board-move K6 done    # refused with the missing Spec criteria + exit 1
node scripts/roleloader.mjs stop                  # or POST /api/shutdown
```

The server is FastAPI + uvicorn over stdlib SQLite (`.osp/roles.db`, WAL + foreign keys). It stores role profiles, per-role work logs (mirrored to `worklog.jsonl`), the commit-request gate, and module-graph snapshots; the database is a rebuildable index, the files are canonical. `OSP_ROLE_PORT` and `OSP_ROLE_DB` override the port and database path, keeping the process container-ready for later Docker packaging. `POST /api/modules/refresh` reuses `scripts/osp_graph.py` (imports → Louvain → PageRank) and `POST /api/commits/requests` → `approve` runs only `git add -- <files>`, `git commit -m <message> -- <files>`, and `git rev-parse HEAD`.

The same CLI drives the M3 dispatch loop: `run-start` → `load` → one sub-agent per role → `request` → `requests`/`approve|reject` → `log` → `run-close`. `/osp-workflow` starts the server when needed, confirms a 1–4 role cast, runs the roles sequentially, gates every commit through the main agent, and stops the server only when it started it.

The board is served too (M4): `GET /api/board` returns the `.osp/kanban.md` rows plus one count per status, `POST /api/board/tasks` appends a backlog row, and `POST /api/board/tasks/{id}/move` moves one under the same done-gate as `scripts/osp_board.py` (bad status 400, unknown id 404, gated done 409 with the missing Spec criteria). Markdown stays canonical and board mutations are never auto-committed — they pass through the commit gate.

## Console (M2)

`console/` is a read-only TypeScript console compiled by `tsc` (no framework, no bundler) and served by the role server at `http://127.0.0.1:6677/`.

```bash
cd console
npm install
npm run build        # src/*.ts -> dist/*.js, copies index.html + styles.css
cd ..
node scripts/roleloader.mjs serve
```

Views: **Roles** (10 cards plus the activation bundle), **Work logs** (list and constellation: role hubs, role/file/date links, pan/zoom/hover/click), **Modules** (community hulls, connected-hub purposes, directed import arrows, isolated list, search, refresh), **Board** (four columns backlog/doing/blocked/done, cards with id, task, spec, updated, note; move buttons and an add form, with a refused done move listing the missing Spec criteria inline). The console is read-only except board add/move; "Refresh analysis" (`POST /api/modules/refresh`) and board changes stay uncommitted until a commit request is approved. Port 6677 replaces the originally requested 6666 because Chromium blocks 6666 as an IRC unsafe port; `OSP_ROLE_PORT` still overrides it.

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
- **Role system (M1 delivered 2026-10-27)**: 10 role packages + 19 local `osp-*` workflow skills, SQLite store + FastAPI server on 6677, `roleloader` CLI (sync/load/new/serve/stop), activation bundle, dual work log (DB + JSONL), content-snapshot commit gate, module snapshots; M2 TypeScript console (profiles, work-log list + constellation, module graph) and M3 workflow role dispatch + Docker packaging follow
- **Role system (M2 delivered 2026-10-27)**: read-only TypeScript console served at `/` — role profiles, work-log list, constellation (role/file/date links, deterministic layout, pan/zoom/hover), module graph (community hulls, hub purposes, directed imports, isolated list, refresh); `tsc` only, no framework or bundler
- **Role system (M3 delivered 2026-10-27)**: `/osp-workflow` role dispatch — server start/reuse, 1–4 role cast, one sub-agent per role sequentially, commit-request gate, work log with the approved hash, run close (`completed|failed|blocked`), and server stop only when the workflow started it; orchestration verbs in `roleloader`
- **Role system (M4 delivered 2026-10-28)**: kanban in the local server — `GET /api/board` + add/move endpoints reusing `scripts/osp_board.py`'s done-gate, `roleloader board|board-add|board-move`, and a console Board tab (four columns, move buttons, add form, inline refusal); `.osp/kanban.md` stays canonical and mutations are not auto-committed
- **Distribution (when Phase 1 validates)**: npm package with an interactive installer (`npx osp install`) + the skills CLI channel (`npx skills add`) + Claude Code / Codex plugin marketplaces — four channels, one canonical source
