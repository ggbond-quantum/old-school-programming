# Architecture scan — K84

> Superseded in part by K96 (2026-12-10): `skills/serena/SKILL.md` now
> implements the optional read-only code-intelligence advisory. The scan facts
> below remain as of HEAD `3630fe3`.

## Scope

Read-only full scan of the OSP repository at HEAD `3630fe3`, answering: which
OSP skills are governance/process, which are generic method content already
provided by installed capabilities, and where the repository duplicates itself.
This artifact records facts only; the decision belongs to the K84 ADR.

- In scope: `skills/`, `scripts/`, `roles/`, `templates/`, `hooks/`, `tests/`,
  `README.md`, `.gitignore`, `.osp/capabilities.md`, and the SAD/ADR records
  that define the current scope.
- Out of scope: host runtime behavior that cannot be observed here, external
  repositories that are not installed, Git history as proof, and any deletion.
- Method: three independent read-only subagents plus main-agent verification.
  No file was modified except this artifact and the K84 board row.

**Framing update (2026-12-07):** the client rejected both delegating OSP
methods to external skills and merging OSP skills. OSP has already absorbed
those methods, and the overlapping external specs (superpowers, Matt Pocock,
and similar) will be removed by the client later. Every OSP skill stays
functionally independent; the slimming is a wording dedup with one owner per
rule. This scan is therefore used to locate duplicated wording and external
capability gaps, not to delegate or merge. Capability routing considers
installed MCPs, functionally non-overlapping plugins, and functionally
non-overlapping skills. A role `[[menu]]` entry is a responsibility extension,
not a tool whitelist. Serena is an optional code-intelligence capability; other
examples are Wolfram for computation, the review MCP for structured reviews,
Blender/Unreal for 3D, Computer Use for GUI, deployment, and office-plugin for
office formats.

## Repository map

| Path | What is there | Evidence |
|---|---|---|
| `skills/` | 58 skill directories: 1 `old-school-programming` + 57 `osp-*`; each `SKILL.md` is prose plus front-matter, no executable code | `skills/osp-tdd/SKILL.md:1-85`, `skills/osp-codebase-design/SKILL.md:1-114` |
| `scripts/` | 22 stdlib Python modules, about 6.6k lines; gates, state, health, install, package | `scripts/osp_board.py:1-20`, `scripts/osp_commit_gate.py:1-30`, `scripts/osp_hook.py:1-20` |
| `roles/` | 12 role packages (`role.toml` + `SKILL.md` + `SOUL.md`) | `roles/am/role.toml:1-69`, `roles/am/SKILL.md:1-110` |
| `templates/` | 47 Markdown templates grouped as `adr/`, `context/`, `plan/`, `prd/`, `process/`, `sad/`, `spec/`, `trd/` | `templates/adr/adr.md:1-10`, `templates/trd/index.md:1` |
| `docs/` | 203 Markdown files, about 15.2k lines; SAD, ADR, PRD, Spec, TRD, plans, research | `docs/sad/03_context_and_scope.md:1-100`, `docs/adr/2026-12-07-plugin-installation.md:1-10` |
| `tests/` | 36 `test_*.py` modules covering scripts, hooks, install, routes, templates, manifests | `tests/test_osp_board.py:1-10`, `tests/test_hook_errors.py:1-10` |
| `hooks/` and `.trae/hooks.json` | Four host events (SessionStart, PreToolUse, PostToolUse, Stop) all call `osp_hook.py` | `hooks/hooks.json:1-53`, `.trae/hooks.json:1-51` |
| `plugin/` | Generated plugin tree, gitignored, not repository content | `.gitignore:47`, `.osp/context/scans/K74-architecture-scan.md:39-45` |
| `.osp/` | Durable and derived project state: board, plan, state, inbox, attention, capabilities, worklogs | `.osp/kanban.md:1-8`, `.osp/state.md:1-8`, `.osp/capabilities.md:1-20` |

Documented counts drift from reality: `README.md:11` and `README.md:164` say
"27 `osp-*` skills"; the tree has 57. `README.md:160-180` lists 8 of 22
scripts.

## Module boundaries and coupling

### The skill layer is prose, not code

Every `skills/*/SKILL.md` states a contract: trigger, procedure, gates, done
and evidence. Scripts are invoked by prose commands such as
`python scripts/osp_board.py add ...` (`skills/osp-triage/SKILL.md:82-84`).
There is no skill runtime, no shared skill library, and no code import between
skills. This is why most skills have no mechanical enforcement: they are
instructions to the host agent, not callable modules.

### The automatic path is one hook module

Only `osp_hook.py` is on an automatic host path. The observed import chain is
`osp_hook.py` -> `osp_trigger.py` -> `osp_board.py`
(`scripts/osp_hook.py:164-170`, `scripts/osp_trigger.py:30-45`). Every other
script is dormant until a skill or a human invokes it. Orca-specific writeback
(`osp_brief.py`, `osp_events.py`) runs only in the optional L1 path
(`skills/osp-dispatch/SKILL.md:29-92`).

### Role layer is a persona/menu wrapper over skills

`role.toml` carries identity and menu entries; `skill = "..."` points at an
existing skill (`roles/am/role.toml:7-69`). Three roles have prompt-only menus
with no `skill=` link (`roles/builder/role.toml:10-20`,
`roles/r-analyst/role.toml:10`, `roles/reviewer/role.toml:10`). Role ids and
directory names are immutable and must match (`roles/am/SKILL.md:5-8`).

### Template layer is a schema library

47 templates are referenced by group in `osp-doc` and by exact path in Spec
skills. One file, `templates/trd-change.md`, has no reference. The rest encode
OSP document schemas (SAD/TRD/PRD/Spec/ADR), not generic office formatting.

## Data pipelines

1. **Skill invocation.** Host loads `SKILL.md` -> agent follows prose -> calls
   a script or edits a document -> writes `.osp/` state. Example:
   triage -> `osp_board.py add/move` -> `.osp/kanban.md`
   (`skills/osp-triage/SKILL.md:82-87`).
2. **Hook pipeline.** Host event -> `osp_hook.py` -> `osp_trigger.py` ->
   `.osp/triggers.jsonl` / `.osp/kanban.md` (`hooks/hooks.json:1-53`).
3. **Commit gate.** `.osp/commit-request.json` -> Git `pre-commit` /
   `commit-msg` / `post-commit` -> `osp_commit_gate.py` -> archive under
   `.osp/commit-history/` (`README.md:122-135`, `scripts/osp_commit_gate.py:24-106`).
4. **Merge gate.** `osp_merge_gate.py check` -> mandatory merge ticket ->
   human approval -> local `--no-ff` merge (`skills/osp-merge/SKILL.md:12-105`).
5. **Docs pipeline.** `templates/` -> `docs/` -> `osp_docs_index.py rebuild` ->
   `osp_sad_check.py` for SAD version pairs
   (`skills/osp-propagate/SKILL.md:27-47`).

## Schemas and config

| Schema | Location | Shape |
|---|---|---|
| Board | `.osp/kanban.md` | 8 columns: id, task, type, status, primary_doc, updated, note, parent (`scripts/osp_board.py:40`) |
| Contract | `.osp/contract.json` | enforcement mode, file scope, dependency and hash policy (`skills/osp-arm/SKILL.md:20-43`) |
| Install | `.osp/install.json` | `osp_root`, host scopes, hook records (`README.md:42-45`) |
| Commit request | `.osp/commit-request.json` | role, item, session, message, files, evidence, status (`README.md:124-131`) |
| Worklog | `.osp/roles/<id>/worklog.jsonl` | schema v2, append-only (`skills/osp-worklog/SKILL.md:16-37`) |
| Attention ticket | `.osp/inbox.jsonl` / `~/.osp/attention.jsonl` | id, type, severity, item, question, options (`skills/osp-attention/SKILL.md:20-43`) |

## Entry points

- User entry: the seven workflow skills and the AM menu
  (`roles/am/role.toml:7-69`).
- Automatic entry: the four hook events (`hooks/hooks.json:1-53`).
- Manual entry: scripts listed in `README.md:160-180` and in skill procedures.
- No server, database, web console, or terminal CLI
  (`README.md:3-6`, `docs/adr/2026-12-01-remove-runtime-cli.md:1-20`).

## Tests

| Group | Count | Target |
|---|---:|---|
| Direct script tests | 16 | attention, board, brief, check, cleanup, docs_index, events, init, merge_gate, metrics, package, sad_check, trigger, watchdog, worklog, commit_gate |
| Install tests | 3 | `osp_install.py`, migration, scopes |
| Hook/state tests | 4 | `osp_hook.py`, `OSP_ROOT`, state contract, schema contracts |
| Route/skill tests | 10 | architecture lane, bug/experiment/mvp/refactor routes, help, roundtable, routing, teaching, templates |
| Host/eval/version tests | 3 | host manifests, eval runner, version consistency |

`tests/__pycache__/` contains 21 orphan `.pyc` modules whose sources were
removed (console, server, roles.db, graph/eval era). `.pytest_cache/` still
lists those 57 test files. This is build residue, not repository content.

## Existing SAD views, decision log, ADRs, and change TRDs

- SAD 03 defines OSP as the layer between one human and an optional multi-agent
  platform; it decides attention, document truth, and gates
  (`docs/sad/03_context_and_scope.md:11-16`). Its scope excludes any server,
  database, console, or terminal CLI (`docs/sad/03_context_and_scope.md:81-91`).
- SAD 05 describes the building blocks: docs, `.osp/` state, roles, skills,
  scripts, templates (`docs/sad/05_building_block_view.md:13-80`).
- ADR 2026-12-01 records OSP as a governance layer after Orca
  (`docs/adr/2026-12-01-osp-scope-after-orca.md`).
- ADR 2026-12-07 records one bundle installed by each host
  (`docs/adr/2026-12-07-plugin-installation.md:38-74`).
- No ADR addresses duplication between OSP method skills and installed
  external capabilities. That is the K84 gap.

## Installed external capability inventory

From `.osp/capabilities.md:23-48` and `.osp/capabilities.md:54-87`:

| Layer | Installed capability | Relevant coverage |
|---|---|---|
| MCP | `mcp_plugin_code-review-report-plugin_review-report` | Structured code review, finding evidence, per-finding fix interaction |
| MCP | `WolframLanguage` | Symbolic/numeric computation for algorithm and experiment work |
| MCP | `blender`, `unreal-mcp` | 3D modeling, game assets, scene work |
| MCP | `mcp_Computer_Use` | GUI automation outside the repository |
| MCP | `mcp_plugin_trae-capabilities_trae-capabilities` | Plugin discovery and suggestions |
| MCP | `mcp_plugin_deployment_deployment` | Deployment and release |
| Plugin | `local:superpowers` 6.2.0 | Overlapping method spec: TDD, debugging, review, plans, subagents, worktrees. OSP absorbed these; not a dependency and the client will remove it |
| Plugin | `trae-remote-official:deep-research-assistant` | Capability plugin: external research and evidence gathering |
| Plugin | `trae-remote-official:trae-design` | Capability plugin: UI design, design systems |
| Plugin | `trae-remote-official:office-plugin` | Capability plugin: DOCX/PDF/XLSX/PPTX production |
| User skills | 595 skill files | Mixed: capability skills (Zotero, paper-lookup, office, browser, etc.) and overlapping method skills (`tdd`, `code-review`, `domain-modeling`, `codebase-design`, `prototype`, `research`, `wizard`). Overlapping method skills are not dependencies |
| Not installed | Serena | Optional code-intelligence MCP: LSP/symbol-level code retrieval and editing; not a process framework and not present on this machine |

Capability priority: installed MCP, installed capability plugin, installed
non-overlapping capability skill, then an OSP fallback. Overlapping method skill
specs are excluded. Serena is optional, not a current dependency.

## Method-overlap matrix

| Method | OSP skills | Installed counterpart(s) | Overlap | OSP delta that remains |
|---|---|---|---|---|
| TDD loop | `osp-tdd`, `osp-build`, `osp-implement-spec` | superpowers `test-driven-development`; user `tdd` | High | Pre-agreed seams, OSP evidence/criterion map, commit-gate integration (`skills/osp-tdd/SKILL.md:27-85`) |
| Code review | `osp-code-review`, `osp-receive-review` | MCP `code-review-report-plugin`; superpowers `requesting-code-review` / `receiving-code-review`; user `code-review` | High; MCP is first choice | Review depth matrix, Spec acceptance lens, writeback to Spec/worklog (`skills/osp-code-review/SKILL.md:21-121`) |
| Planning and execution | `osp-build`, `osp-implement-spec`, `osp-decompose` | superpowers `writing-plans`, `executing-plans`, `subagent-driven-development`, `dispatching-parallel-agents` | High | Work-item/ticket graph, L0/L1 dispatch, commit and merge gates (`skills/osp-implement-spec/SKILL.md:28-120`) |
| Debugging | Bug route, `osp-baseline` | superpowers `systematic-debugging`; user `diagnosing-bugs` | Partial; OSP has no dedicated debugging procedure | Repro prerequisite, failure signature, baseline, Bug gates (`skills/osp-bug/SKILL.md:37-69`) |
| Brainstorming | `osp-brainstorming` | superpowers `brainstorming`; user `brainstorming` | High | OSP note path and Spec handoff only (`skills/osp-brainstorming/SKILL.md:33-106`) |
| Socratic framing | `osp-problem-definition`, `osp-grill`, `osp-advanced-elicitation` | user `grilling` | Partial | Round=ticket=touch budget, question caps, framing gate (`skills/osp-grill/SKILL.md:13-92`) |
| Domain modeling | `osp-domain-modeling` | user `domain-modeling` | Near-verbatim | SAD 12/08 delta path (`skills/osp-domain-modeling/SKILL.md:22-62`) |
| Codebase design | `osp-codebase-design` | user `codebase-design` | Near-verbatim | SAD 05/08 delta path (`skills/osp-codebase-design/SKILL.md:72-95`) |
| Prototype | `osp-prototype` | user `prototype` | Near-verbatim | Prototype branch and capture rule (`skills/osp-prototype/SKILL.md:30-45`) |
| Human wizard | `osp-wizard` | user `wizard` | Near-verbatim | OSP output note only (`skills/osp-wizard/SKILL.md:71-76`) |
| Research | `osp-deep-recon` | `deep-research-assistant` plugin; user `research` | High | Evidence log and research firewall (`skills/osp-deep-recon/SKILL.md:22-106`) |
| PRD and docs | `osp-prd`, `osp-product-brief`, `osp-prfaq`, `osp-ux`, `osp-doc`, `osp-doc-review`, `osp-propagate` | office-plugin covers file formats, not Markdown document truth | Low | Six-file PRD, SAD/TRD/ADR pipeline, docs index and SAD checks |
| Algorithm and experiment | `osp-algorithm`, `osp-experiment` | Wolfram MCP for computation | Partial | Metric/protocol/verdict gates, pre-registration, child-experiment links |
| Architecture scan | `osp-architecture-scan` | None; serena would add symbol lookup, not artifact/receipt | None | `file:line` evidence map and receipt gate (`skills/osp-architecture-scan/SKILL.md:38-155`) |
| Code intelligence | None | Serena (not installed) | None | No OSP skill implements code intelligence: no skill indexes symbols or runs a language server; "symbols" appears only as ordinary prose in `skills/osp-build/SKILL.md:130` |

## Internal duplication

| Cluster | Duplicated content | Evidence |
|---|---|---|
| Workflow routing | Type -> workflow table appears in both the core and triage | `skills/osp-workflow/SKILL.md:16-24`, `skills/osp-triage/SKILL.md:97-105` |
| Build execution | Parent-branch mode and refactor mode repeated in `osp-build` and `osp-implement-spec` | `skills/osp-build/SKILL.md:72-100`, `skills/osp-implement-spec/SKILL.md:59-88` |
| TDD | Loop and seam rules repeated across `osp-tdd`, `osp-build`, `osp-implement-spec` | `skills/osp-tdd/SKILL.md:27-69`, `skills/osp-build/SKILL.md:144-159` |
| Review | Verify-at-file:line and triage protocol repeated in request and receive skills | `skills/osp-code-review/SKILL.md:47-121`, `skills/osp-receive-review/SKILL.md:14-76` |
| Merge and PR | AM first pass and merge ticket appear in both | `skills/osp-merge/SKILL.md:45-84`, `skills/osp-pr/SKILL.md:69-76` |
| Framing | Eight Socratic categories repeated in problem-definition and advanced-elicitation; grill orchestration repeated | `skills/osp-problem-definition/SKILL.md:53-111`, `skills/osp-advanced-elicitation/SKILL.md:26-51`, `skills/osp-grill/SKILL.md:13-30` |
| PRD | Product brief and PRFAQ both write `index/business` and repeat discovery steps | `skills/osp-product-brief/SKILL.md:20-55`, `skills/osp-prfaq/SKILL.md:20-62`, `skills/osp-prd/SKILL.md:31-42` |
| Documents | `osp-doc`, `osp-propagate`, `osp-doc-review` repeat the SAD/TRD/CONTEXT/index update set | `skills/osp-doc/SKILL.md:32-49`, `skills/osp-propagate/SKILL.md:29-47`, `skills/osp-doc-review/SKILL.md:40-62` |
| Context | `osp-project-context` reads the repo and runs commands, which is `osp-bootstrap`'s job | `skills/osp-project-context/SKILL.md:33-40`, `skills/osp-bootstrap/SKILL.md:10-20` |
| Board and attention | Board, attention, and status all read and describe the same state files | `skills/osp-board/SKILL.md:14`, `skills/osp-attention/SKILL.md:11-18`, `skills/osp-status/SKILL.md:8-17` |
| MVP bootstrap | `osp-architecture-design` restates MVP SAD creation owned by `osp-mvp` | `skills/osp-architecture-design/SKILL.md:32-40`, `skills/osp-mvp/SKILL.md:25-51` |

## Process-only vs mechanically enforced

Mechanically enforced today (script or hook):

- `osp-init`, `osp-merge`, `osp-watchdog`, `osp-attention`, `osp-dispatch`,
  `osp-triage` (board), `osp-sprint-planning` (board), `osp-propagate`
  (docs index), `osp-integrated-acceptance` (SAD check), `osp-bootstrap`,
  `osp-worklog` (event append), and the hook/commit path.
- Evidence: `scripts/osp_init.py:1-20`, `scripts/osp_merge_gate.py:1-30`,
  `scripts/osp_watchdog.py:1-25`, `scripts/osp_attention.py:1-20`,
  `scripts/osp_docs_index.py:1-20`, `scripts/osp_sad_check.py:1-20`.

Process text only (no direct script or hook): the remaining skills, including
`osp-build`, `osp-implement-spec`, `osp-tdd`, `osp-code-review`,
`osp-receive-review`, `osp-baseline`, `osp-qa-generate-e2e-tests`, `osp-feature`,
`osp-bug`, `osp-bug-framing`, `osp-refactor`, `osp-experiment`,
`osp-decompose`, `osp-pr`, `osp-status`, `osp-arm`, `osp-problem-definition`,
`osp-grill`, `osp-brainstorming`, `osp-deep-recon`,
`osp-advanced-elicitation`, `osp-product-brief`, `osp-prfaq`, `osp-prd`,
`osp-ux`, `osp-domain-modeling`, `osp-codebase-design`, `osp-architecture`,
`osp-architecture-design`, `osp-architecture-scan`, `osp-mvp`, `osp-prototype`,
`osp-algorithm`, `osp-retrospective`, `osp-create-epics-and-stories`,
`osp-correct-course`, `osp-doc-review`, `osp-why`, `osp-help`,
`osp-customize`, `osp-party-mode`, `osp-project-context`.

This is not by itself waste: a prose contract is the product of a governance
layer. The waste is duplicated prose and prose that restates an installed
external method without an OSP delta.

## Friction points

- The README understates the skill surface by 30 skills, so a new reader cannot
  trust the inventory (`README.md:11`, `README.md:164`).
- The board contains two different `K83` rows, which breaks id-based lookup
  (`.osp/kanban.md:81`, `.osp/kanban.md:92`).
- Three roles have prompt-only menus, so their actions are not routed through a
  skill (`roles/builder/role.toml:10-20`, `roles/r-analyst/role.toml:10`,
  `roles/reviewer/role.toml:10`).
- 21 removed test modules survive as `.pyc` files, and the pytest cache lists
  them, so test discovery looks larger than the source tree.
- `templates/trd-change.md` is unreferenced.
- Two accepted ADRs still describe removed graph/eval features
  (`docs/adr/2026-10-23-module-eval-metrics.md`, `docs/README.md:414-423`).
- Many gates are judgment-based, so the prose is load-bearing and cannot be
  deleted merely because no script enforces it.

## Coupling hotspots

- `skills/osp-workflow` owns flow; `skills/osp-triage` owns routing; the routing
  table is copied across the seam.
- `osp-build` / `osp-implement-spec` / `osp-tdd` form one execution cluster with
  three overlapping descriptions.
- `osp-doc` / `osp-propagate` / `osp-doc-review` form one document-writeback
  cluster with three descriptions of the same update set.
- `osp-board` / `osp-attention` / `osp-status` all read `.osp/` state; the
  boundary is the file schema, not a module interface.
- `osp_install` / `osp_package` / host manifests form the distribution cluster;
  it overlaps native host installers but is required for hosts without one.

## Affected modules

`skills/`, `scripts/`, `roles/`, `templates/`, `README.md`, `docs/sad/`,
`docs/adr/`, `docs/CONTEXT.md`, and `tests/` if a skill is deleted or merged.

## Risks and unknowns

- Public skill names are an API surface. Deleting a skill can break existing
  user habits and role menus; merging is safer than deleting.
- External capability availability differs by host: capability plugins and MCPs
  are machine-local, and the code-review MCP is host-specific. OSP still needs
  a minimal fallback when an optional capability is absent.
- Capability priority is installed MCP first, then capability plugin, then a
  non-overlapping capability skill, then the OSP fallback; overlapping method
  skill specs are not dependencies. Serena is optional and not installed.
- Exact per-host coverage of each plugin was not tested in this scan; only the
  installed inventory in `.osp/capabilities.md` was read.

## Receipt

- commit: 3630fe3
- generated: 2026-12-07T17:46:32+08:00
- mode: full
- scope: skills/, scripts/, roles/, templates/, hooks/, tests/, README.md, .gitignore, .osp/capabilities.md, .osp/kanban.md, docs/sad/, docs/adr/, docs/CONTEXT.md
- skipped: docs/prd legacy front-matter (unrelated to K84); host runtime behavior; external repositories not installed; Git history as proof
- method: subagent
- subagent: 559a95f6-1fc5-4518-9c42-f1d50fafaaae, 384d4ae0-95ef-4b4d-b1bf-0c69fd57b657, 2399e657-9f3c-4f1e-8a22-b0950951d893
- token_cost: unknown
- freshness: 3630fe3
- evidence_count: 58
