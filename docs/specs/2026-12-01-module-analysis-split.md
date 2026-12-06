# Spec: Split module analysis into TopoCodology

- Date: 2026-12-01
- Status: satisfied
- traces_to: ADR docs/adr/2026-12-01-module-analysis-split.md
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/architecture.md

## Background

Module analysis currently lives in OSP as `scripts/osp_graph.py` and `scripts/osp_eval.py`, with a server API, SQLite snapshot tables, a console Modules view, two skills, and dedicated tests. It is general-purpose repository analysis, not role or gate infrastructure. This Spec extracts it into the standalone TopoCodology project (package `topocodology`, CLI `topo`) and removes the duplicate surface from OSP.

## Target state

**Move to TopoCodology:** import extraction, Louvain, PageRank, mermaid/DOT rendering, MQ/TurboMQ/MoJoFM, reference-partition validation, the graph/eval CLI, their tests, and the two skills.

**Remove from OSP:** `scripts/osp_graph.py`, `scripts/osp_eval.py`, `osp graph|eval` verbs, `server/modules.py`, `/api/modules*`, module snapshot writes, the console Modules tab, `skills/osp-graph`, `skills/osp-eval`, and their package payload entries. Historical ADRs/Specs/Plans stay unchanged.

**Keep in OSP:** role packages, all other skills, work logs, commit gate, evidence gate, OBSERVING/ARMED, kanban and its done-gate, document pipeline, installer, Roles/Work logs console, and the L0 directory snapshot produced by `osp_init`.

## Contract

- **TopoCodology CLI:** `topo graph --root <path> [--out <dir>] [--format json,md,dot]` and `topo eval --root <path> [--out <dir>] [--reference <file>]`. Both accept `--json` and print a receipt.
- **JSON:** graph output carries `nodes`, `edges`, `purposes`, `paths`, `communities`, `ranks`, `isolated`, and a `receipt`; eval output carries `summary`, `clusters`, `mojofm`, and a `receipt`. Keys are stable within a major version.
- **Exit codes:** a valid analysis (including no importable files or zero edges) exits 0 and states the no-signal boundary; argument/IO errors exit 2.
- **OSP integration:** an OSP skill or agent may call `topo` when present and report `BLOCKED: missing topo` otherwise. OSP code never imports TopoCodology.
- **Frozen data:** `graph_snapshots`, `modules`, and `module_edges` remain in existing databases as read-only history; no new rows are written and no table is dropped in this change.

## Migration inventory

| Surface | Files | Action | Verification |
|---|---|---|---|
| Graph analyser | `scripts/osp_graph.py` | move to TopoCodology | TopoCodology tests; parity output |
| Eval analyser | `scripts/osp_eval.py` | move to TopoCodology | TopoCodology tests; parity metrics |
| Analyser tests | `evals/test_osp_graph.py`, `evals/test_osp_eval.py` | move to TopoCodology `tests/` | TopoCodology suite passes |
| Graph/eval skills | `skills/osp-graph/`, `skills/osp-eval/` | move to TopoCodology; OSP keeps none | `skills/` has no graph/eval directory |
| CLI verbs | `cli/osp.py` | remove `graph`/`eval` from `SCRIPT_VERBS` and usage | `osp graph` is unknown; CLI tests updated |
| Server API | `server/app.py`, `server/modules.py` | delete module and routes | `/api/modules` returns 404; `/api/modules/refresh` returns no success (404 or 405) |
| Server schema usage | `server/db.py`, `tests/test_db.py` | stop creating/writing snapshots; keep legacy tables frozen | schema test no longer expects module writes |
| Console | `console/src/main.ts`, `api.ts`, `types.ts`, `views/modules.ts`, `module-layout.ts`, `styles.css`, `index.html` | remove tab, view, API methods, types, module CSS; keep `canvas.ts`/`graph.ts` for the constellation | `npm run build`; no `modules` hash |
| Capability routing | `scripts/osp_capabilities.py` | remove graph/eval fallbacks; mention TopoCodology as optional external | routing test updated |
| Packaging | `scripts/osp_package.py`, plugin manifests | remove moved skills/scripts from payload text and counts | package test; payload inspection |
| Init text | `scripts/osp_init.py` | keep L0 directory snapshot; point deeper analysis to TopoCodology | init test; generated `architecture.md` wording |
| Docs | `README.md`, `docs/README.md`, PRD features, TRD architecture/conventions | remove in-tree graph/eval sections; add a TopoCodology pointer | reference sweep |
| Generated outputs | `.osp/context/graphs/`, `.osp/context/metrics/` | leave untouched; regenerate only via TopoCodology `--out` | no OSP code writes them |

## Ordered steps

1. **Scaffold TopoCodology** in a new repository with `pyproject.toml`, a `topocodology` package, a CLI entry point, README, and the two analysers moved verbatim where possible.
2. **Port the tests** from `evals/` to TopoCodology `tests/`, adapt imports, and add JSON-contract and exit-code tests.
3. **Parity check**: run old OSP scripts and new TopoCodology on this repository; compare node/edge/community counts and eval metrics; record the receipt in the TopoCodology repo.
4. **Remove OSP server surface**: routes, `server/modules.py`, module writes, and server tests; freeze existing tables.
5. **Remove OSP CLI and console surface**: `osp graph|eval`, Modules tab/view/types/styles; rebuild the console.
6. **Remove skills and packaging entries**; sweep capability routing and init wording.
7. **Update docs** (README, docs/README, PRD, TRD) and add a deprecation note pointing `osp graph|eval` users to TopoCodology.
8. **Full verification**: OSP pytest, node tests, console build; TopoCodology tests; zero remaining in-tree references outside historical docs; `osp_init` still runs.

## Acceptance criteria

- [x] C1 TopoCodology is a standalone repository with a zero-dependency `topo graph` / `topo eval` CLI; its tests pass from a clean environment.
- [x] C2 TopoCodology JSON contains the graph/eval keys listed in the Contract; no-signal analysis exits 0 and states the boundary.
- [x] C3 TopoCodology run on this repository matches the pre-split OSP output for node count, edge count, community count, and MQ/TurboMQ/MoJoFM within the documented tolerance (exact match expected).
- [x] C4 OSP has no `scripts/osp_graph.py` or `scripts/osp_eval.py`; no OSP module imports either; `/api/modules*` has no handler (GET 404, POST 405 from the static mount).
- [x] C5 `osp graph` and `osp eval` are unknown verbs; `tests/test_osp_cli.py` reflects the removal.
- [x] C6 Console has Roles and Work logs only; `npm run build` passes; no `Modules` hash/view/types.
- [x] C7 No `skills/osp-graph` or `skills/osp-eval`; capability routing and package payload counts no longer include them.
- [x] C8 `uv run pytest -q`, `node --test tests/*.test.mjs`, and the console build pass; the exact output is recorded.
- [x] C9 README, docs/README, PRD, and TRD describe the split and point to TopoCodology; historical docs are untouched.
- [x] C10 `python scripts/osp_init.py` still runs and its architecture text points to TopoCodology for import-level analysis.

## Evidence

- TopoCodology: `python -m unittest discover -s tests -q` → `Ran 40 tests ... OK`.
- Parity: `E:\Projects\topocodology\docs\migration-parity.md` — all 14 checks matched; 71 nodes, 87 edges, 5 communities, MoJoFM 41.666667%.
- OSP: `uv run pytest -q` → `243 passed, 1 warning in 134.08s`.
- Node: `node --test tests/*.test.mjs` → `49 pass, 0 fail`.
- Console: `npm run build` → `console built: dist/index.html, dist/styles.css, dist/main.js`.
- API: `tests/test_api_roles.py::test_module_routes_are_gone` — GET 404, POST 405 (no module handler).
- CLI: `tests/test_osp_cli.py::test_graph_and_eval_are_unknown_verbs` — both exit 1.
- Packaging: `tests/test_osp_package.py` passed; `skills/` has 27 `osp-*` skills.
- Init: `python scripts/osp_init.py` ran; `.osp/context/architecture.md` points to TopoCodology.

## Out of scope

- Dropping or migrating the frozen module tables and `workflow_runs` history.
- Moving the role server, installer, or work-log ledger out of OSP.
- Building a TopoCodology UI or an Orca panel.
- Any change to the commit gate, evidence gate, or kanban done-gate.
- Version bump, plugin rebuild, and reinstall of the local runtime (follow-ups).
