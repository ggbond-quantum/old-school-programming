---
type: sad
version: 0.7.0
applies_to: 0.7.0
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
        Counsel[pm, architect, algo-designer, builder]
        Execution[engineer, reviewer]
    end
    subgraph Skills[skills/]
        Four[four type workflows]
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
    Orca[(Orca)]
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
| Worker lead | `pm` | Yes | Owns every delivery item: delivery client interface, PRD/Spec, UI design details through `osp-problem-definition`, specialist chain, review loop, commit batch, done signal. Never carries router duties. |
| Counsel | `architect` | Yes | Architecture design, SAD, invariants, ADRs; diagram reviews; PM-dispatched design worker inside delivery items. |
| Counsel | `algo-designer` | Yes | Algorithm and experiment design; pseudocode reviews; PM-dispatched design worker inside delivery items. |
| Counsel | `builder` | On demand | Design and evolve role packages. |
| Execution | `engineer` | No | Implementation (including UI), TDD, small steps, evidence; game-engine operation, game-asset management, 3D modeling. |
| Execution | `reviewer` | No | Independent review, evidence, write-back. |

The retired `dev` package (merged into `engineer`) was removed by client
decision in K106. `osp-architect` was merged into `architect` in K79 and its
package removed; `architect` is the single architecture role (it absorbed the
ADR-drafting menu entry). The `ui-designer` package was removed by client
decision on 2026-12-17: the PM owns every UI design detail through
`osp-problem-definition` (brainstorm, grill, repeat; Spec `## UI design`), and
the engineer implements UI, game-engine operation, game-asset management, and
3D modeling; no new skill, route, or document type is added.

**Package contents:** `SOUL.md` (persona: Basics bootstrap, Identity,
Principles, and the `## Skills` table — the only file in the package).
Operating procedures live in `skills/osp-*/SKILL.md`. Worklogs live in
`.osp/roles/<id>/worklog.jsonl`, not in the role package. The route lead curates
per-role worklog-record selection in `.osp/context/manifests/<id>.json`
(object schema, parallel `worklog` selectors, cap 20 records), validated and
injected by `osp_brief.py` at brief build time — worklog entries are the
preferred context channel; documents fill only what the log cannot answer.

### BB3 — Process skills (`skills/`)

**Purpose:** encode the workflow as executable instructions for the host agent.

| Group | Skills | Responsibility |
|---|---|---|
| Type workflows | `osp-feature`, `osp-bug`, `osp-experiment`, `osp-mvp` | User-facing entry points for the four work types. |
| Requirements & product | `osp-problem-definition`, `osp-prd`, `osp-trd` | Problem framing, the phased PRD, and the change TRD; the absorbed methods live in each owner's `references/`. |
| Process & team | `osp-triage`, `osp-tickets`, `osp-attention`, `osp-watchdog`, `osp-dispatch`, `osp-board`, `osp-pr`, `osp-propagate`, `osp-init`, `osp-status`, `osp-why`, `osp-arm`, `osp-correct-course`, `osp-retrospective`, `osp-party-mode` | Intake, the shared AM/PM dispatch duty (placement self-check + Orca dispatch execution; ADR 2026-12-17), the PM decomposition decision (slice validity, coverage, ordering; ADR 2026-12-16), board/sprint, PR/merge, document write-back, setup/context/customization, status/help, explanations, enforcement, change control, learning, and roundtable. |
| Design & refactoring | `osp-architecture`, `osp-architecture-design`, `osp-codebase-design`, `osp-build`, `osp-refactor`, `osp-algorithm`, `osp-sad`, `osp-adr`, `osp-spec` | Architecture and algorithm teaching reviews, the architecture spine method, deep modules/domain/prototype, the SAD, ADRs, implementation specs, the refactor discovery and execution method used by T-large Feature/Bug lanes, and the spec-driven build loop in `osp-build` (small steps, TDD red → green, ticket frontier, test generation). |
| Testing & quality | `osp-bug`, `osp-bug-framing`, `osp-experiment`, `osp-code-review`, `osp-receive-review`, `osp-doc-review`, `osp-integrated-acceptance` | Defect framing/fix, evidence experiments, review/response, document consistency review, and baseline/acceptance. |
| Shared contracts | `skills/osp-workflow/` (not a skill) | One contract theme per file (ADR 2026-12-16): `protocol.md` (stage pipeline and gates, the Orca adapter rules, handoff links and budget, lead-role assignment, worker order, triggers/channels), `delivery-git.md` (commit gate, commit flow and messages, branch model, merge queue), `review.md` (timing, matrices, severity, reviewer artifacts), `doc-system.md` (document tiers and container rules), `worklog.md` (record contract), `teaching.md`, `roundtable.md`, plus the README index; `osp-attention`, `osp-watchdog`, and `osp-dispatch` are registered skills (the former `dispatch.md` dissolved into `protocol.md`, `osp-attention` presentation, and `osp-dispatch` per ADR 2026-12-17); loaded by path from the phase entries and the four workflows. |
| Code intelligence | `serena` | Optional code intelligence when the Serena MCP is installed: symbol navigation, references, diagnostics, symbol-level edits, file writes, shell, and debugging; memory writes stay closed; fallback is file reads + grep. |

**Interface:** every skill has `name` and `description` front-matter and a
`SKILL.md`; the host loads only the skill it needs. Each `SKILL.md` is a
self-contained entry (Trigger / Procedure / optional Recipes / Gates / Stop)
of at most 120 lines with the necessary procedure inline (ADR 2026-12-16
inline skill procedures); optional method and route documents live in
`references/` and `routes/` with filenames that carry no `osp-` prefix (for
example the Serena tool catalog and the per-language setup guides).

The `help` mode of `osp-status` is a static, user-invoked beginner guide to the
four workflows and two teaching reviews; it reads no project state and lists no
roles or skills. The `osp-why` entry remains the explanation and teaching
channel.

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
| `osp_dispatch_check.py` | Read-only placement self-check: `Project dir:`, item branch, linked worktree / receipt path. |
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
| `version.py` | The single shipped version constant. |

### BB5 — Runtime state (`.osp/`)

**Purpose:** hold the current board, queue, worklogs, and derived views. The
layout and contracts are detailed in
[views/data-and-state.md](views/data-and-state.md).

| Path | Role | Persistence |
|---|---|---|
| `.osp/kanban.md` | Coarse work-item status | Truth (tracked via the OSP block) |
| `.osp/inbox.jsonl` | Attention tickets | Queue (transient) |
| `.osp/docs/index.jsonl` | Derived document index | Derived (rebuilt) |
| `.osp/state.md` | Route-lead state and health | Derived |
| `.osp/plan.md` | Session checklist mirroring the active Spec | Session (tracked via the OSP block) |
| `.osp/roles/<id>/worklog.jsonl` | Activity and decision ledger | Truth (tracked via the OSP block) |
| `.osp/context/` | Digest and scan cache | Rebuildable |
| `.osp/commit-history/` | Archived commit requests | Gate evidence (ignored) |
| `.osp/experiments/K<n>/runs/` | Raw experiment data | Ignored; hashes in the manifest |

### BB6 — Canonical templates (`templates/`)

**Purpose:** make document creation consistent. Templates are grouped by
document type: `templates/adr/`, `templates/spec/` (spec + bug-spec +
refactor-spec + experiment-spec + algorithm-note), `templates/trd/` (change-TRD
index + 15 chapter files with quick/standard/full scale tiers),
`templates/context/`, and `templates/process/` (minutes);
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
| Work item | `K<n>` | `kanban.md` row + primary-document front-matter | router (account) / worker lead (content) | Unit of continuity and scheduling. |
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

### One family and four types

| Family | Type | Primary document | Human role |
|---|---|---|---|
| Delivery / evidence | Feature | Spec | requirement owner + acceptor |
| Delivery / evidence | Bug | Bug Spec (`.osp/plan.md` for T-small) | problem reporter + acceptor |
| Delivery / evidence | Experiment | Spec (pre-registration + results) | metric definer + verdict acceptor |
| Delivery / evidence | MVP | Item Spec (+ PRD / SAD / TRD / ADR) | product owner + acceptor |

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
| `type` | feature / bug / experiment / mvp |
| `family` | delivery (derived from type; not stored separately) |
| `size` | T-small / T-medium / T-large |
| `severity` | Bug only: P0 / P1 / P2; drives urgency and interruption, not ceremony |
| `stage` | intake / framing / specify / dispatch / execute / review / accept / writeback / close |
| `account_owner` | The route lead: router (AM) for delivery |
| `stage_owner` | The role responsible for the current stage; at most one |
| `links` | `blocked_by` / `informed_by` |
| `parent` | Parent `K<n>` for a child work item; empty for a top-level item |
| `attention` | `budget` / `used` / `slot_state` |
| `session_refs` | Orca run / dispatch / chat id list |

### Invariants

1. A work item has exactly one id, one type, one family, one account owner
   (the router), and at most one stage owner.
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
