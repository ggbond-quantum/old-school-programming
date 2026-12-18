---
type: sad
version: 0.7.1
applies_to: 0.7.1
---

# Software Architecture Document — Old-School Programming (OSP)

- Status: living (current architecture, not a dated snapshot)
- Applies to: OSP 0.7.1
- Owner: `architect` (sole writer); the route lead schedules updates; the
  reviewer checks consistency with the decision log.
- Entry point: this file. Every section is a view of the same system at the same
  version.
- Decision record: [ADR 2026-12-04 — SAD as the top-level architecture document](../adr/2026-12-04-sad-as-top-level-architecture.md)
- Supersedes: the project-level TRD 01–07, archived at
  [docs/trd/archive/2026-12-02-super-agent-workflow/](../trd/archive/2026-12-02-super-agent-workflow/README.md)

## In one sentence

OSP is a **file-based attention scheduler and workflow framework** on top of a
multi-agent platform: human attention is routed only to product, architecture,
and algorithm decisions plus final acceptance; everything else is compiled into
work items that are executed in small steps, verified by evidence, written back
to files, and only then closed.

## Reading paths

### Path A — What is the system made of? (new maintainer onboarding)

1. [01 Introduction and goals](01_introduction_and_goals.md) — why OSP exists and
   what "good" means.
2. [03 Context and scope](03_context_and_scope.md) — who and what the system
   touches.
3. [05 Building block view](05_building_block_view.md) — docs, roles, skills,
   scripts, state, templates, and the six core objects.
4. [08 Crosscutting concepts](08_crosscutting_concepts.md) — front-matter, file
   contracts, truth hierarchy, write ownership, and versioning.
5. [12 Glossary](12_glossary.md) — the terms used everywhere else.

### Path B — How does a change flow through the system?

1. [04 Solution strategy](04_solution_strategy.md) — the organising ideas.
2. [06 Runtime view](06_runtime_view.md) — the seven lifecycles, attention
   protocol, dispatch/merge flow, and watchdog.
3. [views/data-and-state.md](views/data-and-state.md) — where state lives and
   which file wins on conflict.
4. [09 Architecture decisions](09_architecture_decisions.md) — why the flow looks
   this way and which decision is current.

### Path C — Where are the gates and the safety boundaries?

1. [06 Runtime view](06_runtime_view.md) — definition, execution, and completion
   gates; human touch budgets; circuit breakers.
2. [04 Solution strategy](04_solution_strategy.md) — the two-gate model and
   reversibility rules.
3. [10 Quality requirements](10_quality_requirements.md) — quality scenarios,
   metrics, and release evidence.
4. [11 Risks and technical debt](11_risks_and_technical_debt.md) — known failure
   modes and their controls.

## View map

| View | Question it answers |
|---|---|
| [01 Introduction and goals](01_introduction_and_goals.md) | Why does OSP exist, for whom, and what counts as success? |
| [02 Architecture constraints](02_architecture_constraints.md) | What must never be violated? |
| [03 Context and scope](03_context_and_scope.md) | What is inside OSP and what does it only talk to? |
| [04 Solution strategy](04_solution_strategy.md) | What are the few ideas that make the design work? |
| [05 Building block view](05_building_block_view.md) | What are the parts and how do they fit together? |
| [06 Runtime view](06_runtime_view.md) | How does work actually flow, including attention, dispatch, merge, and failure handling? |
| [07 Deployment view](07_deployment_view.md) | How is OSP installed, versioned, upgraded, and run on a machine? |
| [08 Crosscutting concepts](08_crosscutting_concepts.md) | Which rules apply everywhere? |
| [09 Architecture decisions](09_architecture_decisions.md) | Which decisions are current, which are superseded, and how is a conflict resolved? |
| [10 Quality requirements](10_quality_requirements.md) | How do we know the system is good enough? |
| [11 Risks and technical debt](11_risks_and_technical_debt.md) | What can go wrong, and what are we deliberately carrying? |
| [12 Glossary](12_glossary.md) | What do the terms mean? |
| [views/data-and-state.md](views/data-and-state.md) | Where is truth stored, who writes it, and how is it rebuilt? |

`views/data-and-state.md` ships with the first SAD version. `views/gates.md` and
`views/attention.md` are the second batch; until they exist, the gate and
attention detail lives in [06 Runtime view](06_runtime_view.md). A future
`views/data-flow.md` may add a Mermaid data-flow view or formal DFD assets; the
Markdown view remains the entry point.

## Document hierarchy

| Document | Answers | Authority |
|---|---|---|
| **SAD** (`docs/sad/`) | What is the current architecture? | Current architecture truth for this software version; a synthesis, not a decision source. |
| **ADR** (`docs/adr/`) | What was decided, when, and why? | The decision record. The latest accepted decision wins. |
| **TRD** (`docs/trd/<date>-<change>.md`) | What does this one change require technically? | Change-level technical requirement; it may cite SAD views and ADRs. |
| **Spec** (`docs/specs/`) | What must be true for this work item to be accepted? | Durable acceptance criteria and evidence for one work item. |
| **PRD** (`docs/prd/`) | What is the product and for whom? | A living overview plus the phased product requirements. |
| **Algorithm Note** (`docs/algorithms/`) | What is the formal problem, protocol, and verdict? | Algorithm decision record. |

The SAD is **not** a `primary_doc`; it does not participate in the done gate. A
work item's primary document remains its Spec; an ADR or Algorithm Note is a
manual decision document.

## Conflict rule

1. The **latest accepted architecture decision wins**. The decision log in
   [09 Architecture decisions](09_architecture_decisions.md) is ordered by date;
   `supersedes` links are resolved to the tail of the chain.
2. The SAD is a synthesis. Editing SAD prose alone does **not** create a decision
   and cannot override an accepted ADR or decision-log entry.
3. When a decision changes the architecture: write/accept the ADR first, then
   correct the affected SAD views and the decision log in the same work item.
4. A conflict between the docs index and a document is resolved in favour of the
   document; the index is a derived cache and is rebuilt.

## Update and release flow

1. **Architecture-relevant change** — create or update a change-level TRD
   (`docs/trd/<date>-<change>.md`) and, when a decision is made, an ADR or a
   decision-log entry.
2. **Write-back** — the architect updates the affected SAD views and the decision
   log. The reviewer checks that the SAD agrees with the latest decision.
3. **Release** — move `version` and `applies_to` together with the software
   version, then run `python scripts/osp_sad_check.py`. The check verifies
   `type: sad`, a single `version`/`applies_to` pair, and a match with
   `scripts/version.py`.
4. **Trivial change** — a bug fix that does not alter architecture does not edit
   the SAD; the release checklist records "no architecture change".
5. **Docs index** — after any documentation change, rebuild
   `python scripts/osp_docs_index.py rebuild` and run `check`.

## Revision history

| Version | Date | Change summary | Source |
|---|---|---|---|
| 0.7.1 | 2026-12-18 | Dispatch briefs carry the placement: required `--placement` receipt path, `## Working directory` cd-first section, receipt-rooted self-check (K143, ADR 2026-12-18-handoff-carries-placement); merge gate accepts trailing `.osp/`-only state folds after the evidenced commit (K144) | K143, K144 |
| 0.7.0 | 2026-12-17 | Review fixes: hook single-writer deny covers the Replace/Apply/Save tool families routed by `HOOK_MATCHER`; AI-attribution regex requires word-bounded `ai`; `osp_check` skips done-note git resolution outside repos | Code review review-79e1a07f |
| 0.6.1 | 2026-12-17 | Remove `ui-designer`: PM owns UI design details through `osp-problem-definition` and Spec `## UI design`; engineer implements UI, game-engine operation, game-asset management, and 3D modeling | ADR 2026-12-17-remove-ui-designer-role |
| 0.6.1 | 2026-12-17 | Slice terminology rename: item Spec / slice Spec / `slice_of:` / `item_branch` / item-branch mode; glossary notes the former names; real parent/child work items unchanged | ADR 2026-12-17-slice-terminology |
| 0.6.1 | 2026-12-16 | Skill procedures inlined into each SKILL.md (Modes replaced by Recipes); reference filenames drop the osp- prefix; owner-body references removed | K136 |
| 0.6.0 | 2026-12-16 | Single-writer delivery records (post-commit gate derives worklog/kanban notes; hand edits banned); osp-why triages industry-general vs project terms before a glossary delta; osp-init provisions idempotent .gitignore OSP ignore lines | K131/K133/K134 |
| 0.5.1 | 2026-12-16 | Deployment view: bootstrap entry is `/osp-init` (bootstrap mode), not the retired `/osp-bootstrap`; the whole `.osp/bootstrap/` directory is gitignored | K128/K129 |
| 0.5.1 | 2026-12-14 | Role packages resolve from the OSP bundle only; watchdog, SAD, and docs-index checks scope themselves to opted-in conventions | Over-check audit 2026-12-14 |
| 0.5.0 | 2026-12-13 | Role packages are `SOUL.md` + `SKILL.md` with role skills in SOUL; architecture scan folded into refactor discovery, `osp-architecture-design` and `osp-bug-framing` registered, TDD merged into `osp-build`; only `SKILL.md` entries carry YAML | ADR 2026-12-13-role-package-two-files |
| 0.4.2 | 2026-12-12 | Document skills rebuilt by type; `osp-doc` deleted, PRD phased, Spec replaces Plan | ADR 2026-12-12-document-system-type-skills |
| 0.4.2 | 2026-12-12 | Relay/direct interaction modes removed; Orca is the only multi-agent adapter | ADR 2026-12-12-orca-only-adapter |
| 0.4.1 | 2026-12-10 | Grill one-round floor, frontier census, and the no-skip framing gate | Spec 2026-12-10-grill-minimum |
| 0.3.9 | 2026-12-10 | Super-Agent worker layer: router / worker lead / decision lead; one worktree; requirement-first + post-review commit batch | ADR 2026-12-10-super-agent-worker-layer |
| 0.3.8 | 2026-12-09 | PM foreground in relay; front-role and worktree contract | ADR 2026-12-09-pm-front-relay |
| 0.3.7 | 2026-12-09 | Direct mode hands off to the owning bot and stops on handoff failure | Bug K91 |
| 0.3.6 | 2026-12-08 | AM dispatch: work dir first, worktree root, one child branch per bot session | ADR 2026-12-08-am-dispatch-branch-session |
| 0.3.5 | 2026-12-08 | Orca worker worktrees pinned to the repository drive | Bug K89 |
| 0.3.4 | 2026-12-08 | Default client interaction set to direct | Spec 2026-12-08-default-direct |
| 0.3.3 | 2026-12-08 | Client interaction modes: direct by the owning role, relay by the AM | ADR 2026-12-08-direct-client-qa |
| 0.3.2 | 2026-12-07 | One-bundle plugin installation and installer scopes released | ADR 2026-12-07-plugin-installation |
| 0.3.1 | 2026-12-06 | Code-naming conventions view added; 8.5 references it | ADR 2026-12-06-code-naming-conventions |
| 0.3.1 | 2026-12-06 | Worklog contract example in views/data-and-state.md updated to schema v2 | ADR 2026-12-06-worklog-schema-and-skill |
| 0.3.1 | 2026-12-04 | SAD introduced as the top-level architecture document | ADR 2026-12-04-sad-as-top-level-architecture |

## How to extend this document

- Add a new deep-dive view under `docs/sad/views/`; keep this index as the
  navigation entry.
- Every SAD file carries the same `type: sad`, `version`, and `applies_to`
  front-matter. Do not add `id`, `status`, `owner`, `work_item`, or `supersedes`
  by hand; the docs index infers them.
- Prefer Mermaid for diagrams. A formal DFD may add `.puml` or SVG assets, but
  the Markdown view stays the readable entry point.
