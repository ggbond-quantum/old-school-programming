---
type: sad
version: 0.4.2
applies_to: 0.4.2
---

# 05 Building Block View

> Up: [index.md](index.md) · Previous: [04 Solution strategy](04_solution_strategy.md) · Next: [06 Runtime view](06_runtime_view.md)

## Whitebox overall system

```mermaid
flowchart TB
    subgraph Docs[docs/ — durable truth]
        SAD[SAD]
        ADR[ADRs]
        PRD[PRDs]
        Spec[Specs]
        TRD[change TRDs]
        Algo[Algorithm Notes]
        Minutes[Minutes]
        Plans[Plans]
    end
    subgraph State[.osp/ — runtime state]
        Kanban[kanban.md]
        Inbox[inbox.jsonl]
        Index[docs/index.jsonl]
        Plan[plan.md]
        Worklogs[roles/*/worklog.jsonl]
        History[commit-history/]
        Context[context/ digests]
    end
    subgraph Roles[roles/]
        Manager[am]
        Counsel[pm, architect, algo-designer, ux-designer, ui-designer, b-analyst, builder]
        Execution[engineer, reviewer]
    end
    subgraph Skills[skills/]
        Seven[seven type workflows]
        Core["osp-workflow contracts"]
        Support[doc, research, review, role skills]
    end
    subgraph Scripts[scripts/]
        Gate[commit/merge gates]
        Board[board + attention]
        Exec[brief + events]
        Health[watchdog + metrics]
        DocsTool[docs index + SAD check]
        Distribution[install + package + init + hook]
    end
    subgraph Templates[templates/]
        DocTemplates[canonical document templates]
    end
    Git[(Git)]
    Orca[(Orca L1)]
    Home[(~/.osp/attention.jsonl)]

    Manager --> Kanban
    Manager --> Inbox
    Manager --> Plan
    Counsel --> Docs
    Execution --> Docs
    Execution --> Worklogs
    Five --> Roles
    Core --> Five
    Support --> Docs
    Gate --> Git
    Board --> Kanban
    Board --> Inbox
    Exec --> Orca
    Exec --> Worklogs
    Health --> Index
    Health --> Kanban
    DocsTool --> Index
    Distribution --> Git
    Distribution --> Home
    DocTemplates --> Docs
    Docs --> Index
```

## Building blocks

### BB1 — Document system (`docs/`)

**Purpose:** hold every durable decision, requirement, specification, and
glossary. Markdown is the source; Git is the history.

| Block | Location | Responsibility |
|---|---|---|
| SAD | `docs/sad/` | Current top-level architecture truth; this document. |
| ADR | `docs/adr/` | Accepted decisions and their consequences. |
| PRD | `docs/prd/<date>-<title>/` | Product intent, features, flows, roadmap, structure. |
| Spec | `docs/specs/<date>-<title>.md` | Durable acceptance criteria and evidence for one work item. |
| Change TRD | `docs/trd/<date>-<change>.md` | Technical requirements for one feature or bug change. |
| Algorithm Note | `docs/algorithms/<date>-<title>.md` | Formal problem, metric, protocol, results, verdict. |
| Minutes | `docs/meetings/<date>-<slug>.md` | Durable record of one roundtable: topic, cast, conflicts, evidence-backed conclusions, unresolved, next action. |
| Plan | `docs/plans/<date>-<title>.md` | Sequencing only; never a truth source. |
| Glossary | `docs/CONTEXT.md` when present | Domain terms shared by documents and code. |

**Interface:** YAML front-matter is the document contract; the docs index reads
it. The SAD uses `type: sad`, `version`, `applies_to`; other types keep their
existing keys.

### BB2 — Role packages (`roles/<id>/`)

**Purpose:** define who does what. A role menu surfaces common responsibilities
and never restricts which capabilities a role may use. A role is
decoupled from any particular agent id.

| Layer | Roles | Human-visible | Responsibility |
|---|---|---|---|
| Router | `am` | Yes (home) | Delivery intake, work item, one branch/worktree, PM handoff, merge queue, close. No specialist routing or content decisions. |
| Worker lead | `pm` | Yes | Owns every delivery item in both modes: delivery client interface, PRD/Spec, specialist chain, review loop, commit batch, done signal; relay router. |
| Decision lead | `architect` | Yes | User-initiated architecture decisions, SAD, invariants, ADRs; PM-dispatched design worker inside delivery items. |
| Decision lead | `algo-designer` | Yes | User-initiated algorithm decisions, problem formalization, metrics, baselines, protocol, Algorithm Note; PM-dispatched design worker inside delivery items. |
| Counsel | `ux-designer` | On demand | Flows, states, interaction contracts. |
| Counsel | `ui-designer` | On demand (implementation) | UI design, game-engine operation, game-asset management, 3D modeling. |
| Counsel | `b-analyst` | On demand | Early exploration, research, feasibility. |
| Counsel | `builder` | On demand | Design and evolve role packages. |
| Execution | `engineer` | No | Implementation, TDD, small steps, evidence. |
| Execution | `reviewer` | No | Independent review, evidence, write-back. |

Retired roles keep their directories and worklogs: `dev` (merged into
`engineer`) is marked inactive in `role.toml`. `osp-architect` was merged into
`architect` in K79 and its package removed; `architect` is the single
architecture role (it absorbed the ADR-drafting menu entry).

**Package contents:** `SOUL.md` (persona: Basics bootstrap, Identity,
Communication style, Principles — the first file a bot receives),
`role.toml` (machine config: `id`, `name`, `title`, mission, `menu`), and
`SKILL.md` (operating procedure). Worklogs live in
`.osp/roles/<id>/worklog.jsonl`, not in the role package. The route lead curates
per-role worklog-record selection in `.osp/context/manifests/<id>.json`
(object schema, parallel `worklog` selectors, cap 20 records), validated and
injected by `osp_brief.py` at brief build time — worklog entries are the
preferred context channel; documents fill only what the log cannot answer.

### BB3 — Process skills (`skills/`)

**Purpose:** encode the workflow as executable instructions for the host agent.

| Group | Skills | Responsibility |
|---|---|---|
| Type workflows | `osp-feature`, `osp-bug`, `osp-refactor`, `osp-experiment`, `osp-architecture`, `osp-algorithm`, `osp-mvp` | User-facing entry points for the seven work types. |
| Architecture lane | `osp-architecture-scan`, `osp-baseline`, `osp-doc-review`, `osp-bug-framing`, `osp-decompose`, `osp-propagate`, `osp-integrated-acceptance` | T-large Feature/Bug evidence, review, decomposition, write-back, and acceptance. |
| Shared contracts | `skills/osp-workflow/` (not a skill) | Stage/gate protocol, teaching rules, roundtable triggers; loaded by path from the seven workflows. |
| Document | `osp-doc`, `osp-prd`, `osp-product-brief`, `osp-ux`, `osp-domain-modeling`, `osp-codebase-design`, `osp-architecture-design` | Produce and validate durable documents. |
| Delivery | `osp-build`, `osp-implement-spec`, `osp-tdd`, `osp-wizard`, `osp-qa-generate-e2e-tests` | Build one Spec or a ticket frontier in small steps. |
| Review / merge | `osp-code-review`, `osp-receive-review`, `osp-merge`, `osp-pr` | Independent review, feedback intake, branch integration. |
| Code intelligence | `serena` | Optional read-only symbol navigation, references, and diagnostics when the Serena MCP is installed; edits stay in the normal editor; fallback is file reads + grep. |
| Extension | `osp-extension` | Declarative discipline registry: stages, checklist items, document requirements, optional skill; validated by `scripts/osp_extension.py`; opt-in per work item. |
| Attention / state | `osp-triage`, `osp-attention`, `osp-board`, `osp-status`, `osp-watchdog`, `osp-arm`, `osp-why` | Queue, state, health, enforcement, explanations. |
| Research / design | `osp-problem-definition`, `osp-grill`, `osp-brainstorming`, `osp-deep-recon`, `osp-advanced-elicitation`, `osp-prototype`, `osp-party-mode` | Frame the problem before committing to a solution. |
| Lifecycle | `osp-init`, `osp-bootstrap`, `osp-sprint-planning`, `osp-create-epics-and-stories`, `osp-correct-course`, `osp-retrospective`, `osp-help`, `osp-customize`, `osp-dispatch` | Project setup, planning, corrections, learning, operations. |

**Interface:** every skill has `name` and `description` front-matter and a
`SKILL.md`; the host loads only the skill it needs.

`osp-help` is a static, user-invoked beginner guide to the seven workflows; it
reads no project state and lists no roles or skills.

### BB4 — Deterministic scripts (`scripts/`)

**Purpose:** enforce contracts without a server. All shipped scripts are
standard-library Python.

| Script | Responsibility |
|---|---|
| `osp_commit_gate.py` | Validate the approved commit request against the staged files; archive the request. |
| `osp_merge_gate.py` | Local branch merge gate: first pass, ticket, merge record. |
| `osp_board.py` | Kanban read/write and the type-aware done gate. |
| `osp_attention.py` | Global attention ledger: reserve, release, expire, rebuild, digest. |
| `osp_brief.py` | Build a bounded, self-contained dispatch brief. |
| `osp_events.py` | Write Orca events back to worklogs and Spec checkboxes. |
| `osp_trigger.py` | Normalize external triggers, apply the source/duplicate/item fast path, and expose thread and pending views. |
| `osp_capabilities.py` | Scan each detected agent's skills, plugins, and MCP configs, and write the per-agent capability inventory. |
| `osp_docs_index.py` | Rebuild/check the derived docs index from front-matter. |
| `osp_sad_check.py` | Verify SAD `type: sad` and a single `version`/`applies_to` matching the target version (`VERSION`, then `scripts/version.py`). |
| `osp_watchdog.py` | Gate, index, front-matter, board, attention, bypass, and worktree health. |
| `osp_metrics.py` | Attention, flow, and quality counts; retro prompts. |
| `osp_init.py` | Bootstrap or refresh the `.osp/` structure and context digests. |
| `osp_check.py` | Read-only integrity check of `.osp/`: existence, parseability, minimal schema, and unsafe paths. |
| `osp_cleanup.py` | Remove only generated legacy paths. |
| `osp_install.py` | Install hooks and runtime config into a project. |
| `osp_package.py` | Build the portable plugin tree and install it into the local registry. |
| `osp_hook.py` | Host hook entry: SessionStart, PreToolUse, PostToolUse, Stop. |
| `osp_bootstrap.py` | Distill install/verify steps into `.osp/bootstrap/contract.md`. |
| `version.py` | The single shipped version constant. |

### BB5 — Runtime state (`.osp/`)

**Purpose:** hold the current board, queue, worklogs, and derived views. The
layout and contracts are detailed in
[views/data-and-state.md](views/data-and-state.md).

| Path | Role | Persistence |
|---|---|---|
| `.osp/kanban.md` | Coarse work-item status | Truth (committed) |
| `.osp/inbox.jsonl` | Attention tickets | Queue (transient) |
| `.osp/docs/index.jsonl` | Derived document index | Derived (rebuilt) |
| `.osp/state.md` | Route-lead state and health | Derived |
| `.osp/plan.md` | Session checklist mirroring the active Spec | Session |
| `.osp/roles/<id>/worklog.jsonl` | Activity and decision ledger | Truth (committed) |
| `.osp/context/` | Digest and scan cache | Rebuildable |
| `.osp/commit-history/` | Archived commit requests | Gate evidence (ignored) |
| `.osp/experiments/K<n>/runs/` | Raw experiment data | Ignored; hashes in the manifest |

### BB6 — Canonical templates (`templates/`)

**Purpose:** make document creation consistent. Templates are grouped by
document type: `templates/adr/`, `templates/spec/` (spec + bug-spec +
refactor-spec + experiment-spec + algorithm-note), `templates/trd/` (change-TRD
index + 15 chapter files with quick/standard/full scale tiers),
`templates/plan/`, `templates/context/`, and `templates/process/` (minutes);
the living-doc templates `templates/sad/` and `templates/prd/` scaffold the two
living documents. Obsolete templates are git history, not assets.

### BB7 — Generated plugin package (`plugin/`)

**Purpose:** a portable, versioned tree for the local plugin registry. It is
built by `scripts/osp_package.py` from `skills/`, `roles/`, `templates/`,
`rules/`, and `scripts/`, with `.trae-plugin/plugin.json` and
`.claude-plugin/plugin.json`. The directory is generated and gitignored; it is
not a truth source.

The repository root is now the installable bundle: it carries the host
manifests (`plugin.json`, `.claude-plugin/`, `.codex-plugin/`,
`.cursor-plugin/`, `.kimi-plugin/`, `.hermes-plugin/`, `.factory-plugin/`,
`.trae-plugin/`, `gemini-extension.json`, `qwen-extension.json`) and the Claude
plugin hook file `hooks/hooks.json`. `osp_package.py` remains a transitional
builder for the local Trae/Claude registry.

### BB8 — Global attention ledger (`~/.osp/attention.jsonl`)

**Purpose:** the only cross-project state. It records `reserve`, `release`, and
`expire` events for human attention slots. It stores scheduling metadata only;
project content stays in each project's `.osp/`.

## Object model

The system has exactly six objects. The first five are durable or semi-durable;
the gate is a behavioural object.

| Object | Identifier | Persistence | Owner | Purpose |
|---|---|---|---|---|
| Work item | `K<n>` | `kanban.md` row + primary-document front-matter | router (account) / worker lead or decision lead (content) | Unit of continuity and scheduling. |
| Decision ticket | `D<n>` | `.osp/inbox.jsonl` | Requester / route lead records | The only thing allowed to consume human attention. |
| Task | Orca dispatch id | Orca run/task (transient) + worklog | router or worker lead dispatches / worker executes | Self-contained brief; no third index. |
| Artifact | Path + front-matter id | `docs/` + derived docs index | pm / architect / algo-designer | PRD / TRD / Spec / ADR / Algorithm Note / SAD. |
| Evidence | Commit hash + command | Worklog + Spec checkboxes + commit | Reviewer | The agent side of the two-gate model. |
| Gate | Name | Git hooks / inbox / Spec | System | Commit / merge / evidence / decision / done. |

The work item is the join key:

```text
K<n>
 ├─ primary doc ──> docs/... ──(document event)──> .osp/docs/index.jsonl
 ├─ decision tickets ──> .osp/inbox.jsonl
 ├─ tasks ────> Orca dispatch ──> .osp/roles/<id>/worklog.jsonl
 ├─ links ────> blocked_by / informed_by (other K)
 └─ attention ──> slot / budget / used
```

Roles are executors, not work state; they do not appear in the object model.

### Two families and seven types

| Family | Type | Primary document | Human role |
|---|---|---|---|
| Decision | Architecture | ADR (+ SAD view updates) | owner + acceptor |
| Decision | Algorithm | Algorithm Note (protocol + conclusion) | owner + acceptor |
| Delivery / evidence | Feature | Spec | requirement owner + acceptor |
| Delivery / evidence | Bug | Bug Spec (`.osp/plan.md` for T-small) | problem reporter + acceptor |
| Delivery / evidence | Refactor | Refactor Spec | goal owner + acceptor |
| Delivery / evidence | Experiment | Spec (pre-registration + results) | metric definer + verdict acceptor |
| Delivery / evidence | MVP | Parent Spec (+ PRD / SAD / TRD / ADR) | product owner + acceptor |

Only two link types exist:

- `blocked_by` — hard dependency; execution cannot start until it is closed.
- `informed_by` — soft dependency; work may start with a provisional decision.

### Work-item fields

Fields live in two places, avoiding a third index:

1. **Kanban row:** `id / task / type / status / primary_doc / updated / note / parent`.
2. **Primary-document front-matter:** `id / type / work_item / status / supersedes / owner / created`.

A Bug T-small without a durable primary document keeps its fields in the
metadata block of `.osp/plan.md`; a Feature T-small always has a small Spec.

| Logical field | Meaning |
|---|---|
| `type` | feature / bug / experiment / architecture / algorithm |
| `family` | decision / delivery (derived from type; not stored separately) |
| `size` | T-small / T-medium / T-large |
| `severity` | Bug only: P0 / P1 / P2; drives urgency and interruption, not ceremony |
| `stage` | intake / framing / specify / dispatch / execute / review / accept / writeback / close |
| `account_owner` | The route lead: router for delivery (AM in `direct`, PM in `relay`), decision lead for architecture/algorithm |
| `stage_owner` | The role responsible for the current stage; at most one |
| `links` | `blocked_by` / `informed_by` |
| `parent` | Parent `K<n>` for a child work item; empty for a top-level item |
| `attention` | `budget` / `used` / `slot_state` |
| `session_refs` | Orca run / dispatch / chat id list |

### Invariants

1. A work item has exactly one id, one type, one family, one account owner
   (router or decision lead), and at most one stage owner.
2. Every durable document has front-matter (`id / type / work_item / status /
   supersedes`), except the SAD, whose contract is `type: sad`, `version`,
   `applies_to`. This is the precondition for rebuilding the docs index.
3. Every non-automatically-resolved ticket has `reversibility` and
   `default_action`; tickets are append-only, never deleted, only `withdrawn` or
   `superseded`.
4. Every execution task leaves a dispatch id in the worklog so the log can
   locate the session.
5. A work item is done only after the reviewer evidence gate and the human
   acceptance gate; the route lead may sign neither. The Feature reversible
   exception is in [06 Runtime view](06_runtime_view.md).
6. `.osp/docs/index.jsonl` is a derived cache; `kanban + docs + worklog` are the
   truth.
7. The SAD is not a `primary_doc` and never becomes a gate item.

## Important interfaces

| Interface | Contract | Consumer |
|---|---|---|
| Document front-matter | YAML block at file start | Docs index, watchdog, SAD check |
| Kanban row | Fixed eight columns | Board, watchdog, route lead |
| Inbox event | Append-only JSONL with ticket fields | Attention, watchdog, route lead |
| Worklog line | Append-only JSONL with item/session/evidence | Reviewer, route lead, metrics |
| Commit request | `.osp/commit-request.json` with approved status | Git hooks |
| Attention event | `~/.osp/attention.jsonl` with slot metadata | Global ledger, watchdog |
| Script CLI | Stdlib `argparse`, exit code 0/1 | Skills, hooks, route lead |

## Related views

- State and file contracts: [views/data-and-state.md](views/data-and-state.md)
- Lifecycle, gates, attention, execution, watchdog: [06 Runtime view](06_runtime_view.md)
- Deployment and installation: [07 Deployment view](07_deployment_view.md)
