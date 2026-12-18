---
type: sad
version: 0.7.1
applies_to: 0.7.1
---

# 12 Glossary

> Up: [index.md](index.md) · Previous: [11 Risks and technical debt](11_risks_and_technical_debt.md)

The domain glossary lives at `docs/CONTEXT.md` when present; it holds terms
shared with the product and code. This table covers OSP-specific architecture
terms.

| Term | Definition |
|---|---|
| **AM (Account Manager)** | The **router** for delivery work: intake/triage, the work item, one branch/worktree, the PM handoff, the merge queue, and close. It routes no specialists and makes no content decision. |
| **Router** | The delivery-route process owner: the AM. It hands the whole item to the PM worker lead and never dispatches a specialist. |
| **Worker lead** | The PM for every delivery route: the single delivery client interface, requirement document, specialist chain, review loop, post-review commit batch, and done signal. It never carries router duties. |
| **Route lead** | Umbrella for the role that owns the current route's process: the router or worker lead for delivery. |
| **PM (Product Manager)** | The delivery worker lead: requirements, PRD/Spec, worker chain, and commits. Never the router. |
| **Work item (`K<n>`)** | The unit of continuity and scheduling. A logical object assembled from a board row, a primary document, tickets, tasks, and links. |
| **Primary document** | The durable document that carries a work item's acceptance: the Spec. An ADR or Algorithm Note is a manual decision document, not a work-item primary document. The SAD is never a primary document. |
| **Decision ticket (`D<n>`)** | The only object allowed to consume human attention. Append-only in `.osp/inbox.jsonl`. |
| **Slot** | An attention seat held by a work item in a human-facing stage. The default limit is 3 per human, shared across projects. |
| **Checkpoint** | A scheduled moment when open tickets are presented in a batch digest by the route lead; every ticket names its presenter. |
| **Orca adapter** | The only multi-agent adapter (`skills/osp-workflow/protocol.md`): placement, AM -> PM and PM -> specialist handoffs, events/triggers; dispatch mechanics in `skills/osp-dispatch/SKILL.md`, presentation in `skills/osp-attention/SKILL.md`. There is no interaction-mode field. |
| **Framing** | The mandatory human–agent conversation before a work item enters execution. One grill round is one framing ticket and one touch; the MVP route records up to six rounds inside its single framing ticket. |
| **Two-gate model** | Reviewer evidence gate + human acceptance gate. The route lead may sign neither (Feature reversible exception aside). |
| **Definition / execution / completion gates** | Intake, framing, readiness; commit, merge; acceptance, write-back, done. |
| **Commit gate** | The file-based request plus Git hooks that validate and archive a commit. |
| **Merge gate** | The router's branch first pass, a mandatory human ticket, and a local no-ff merge. |
| **Evidence** | A commit hash plus a command output or other proof recorded in the worklog, Spec checkboxes, or commit request. |
| **Done gate** | The type-aware rule that a work item may move to `done`: Spec criteria checked and children done. |
| **Feature / Bug / Experiment / MVP** | The four work types, all delivery or evidence. |
| **Family** | `delivery`; derived from type and not stored separately. |
| **Refactor method** | The behavior-baseline method used inside T-large Feature/Bug lanes; it is not a work type and has no standalone branch. |
| **T-small / T-medium / T-large** | Size tiers that scale ceremony, not gates. |
| **P0 / P1 / P2** | Bug severity: urgency and interruption, independent of size. |
| **RED / GREEN** | TDD states: a failing test first, then the same test passing. For an Experiment, RED/GREEN apply to the instrument. |
| **Instrument TDD** | Testing the evaluation tool or data pipeline, not the hypothesis. A rejected hypothesis is still a successful experiment. |
| **Pre-registration** | The frozen Experiment protocol committed before the first run; recorded with `frozen_at`. |
| **Framing ticket** | A decision ticket carrying up to four question objects for a grill round. |
| **Consultation ticket** | A reversible, `human_required=false` ticket with a 24-hour default. |
| **One-way door** | An irreversible decision; silence blocks, and no auto-execution is allowed. |
| **Two-way door** | A reversible decision; silence may execute the recommendation and record the assumption. |
| **Touch** | One human message that resolves one or more tickets. The only attention unit. |
| **Digest** | The route lead's checkpoint summary of open tickets, recommendations, and deadlines. |
| **Global attention ledger** | `~/.osp/attention.jsonl`; machine-local `reserve`/`release`/`expire` events for slots, no project content. |
| **Orca** | The external execution platform and the only execution transport. Workers run in the item worktree, dispatched by the router (PM handoff) or the worker lead (specialist stage). Runs and tasks are triggers; files are truth. |
| **Worktree** | An Orca execution workspace; one writer per worktree. |
| **Worklog** | `.osp/roles/<id>/worklog.jsonl`, append-only, committed. The activity and decision ledger. |
| **Kanban** | `.osp/kanban.md`, the committed coarse-status board with `id / task / type / status / primary_doc / updated / note / parent`. |
| **Inbox** | `.osp/inbox.jsonl`, the append-only attention ticket log. |
| **Docs index** | `.osp/docs/index.jsonl`, the derived, deterministic cache of document front-matter. |
| **SAD** | Software Architecture Document: the current top-level architecture truth at `docs/sad/`. |
| **ADR** | Architecture Decision Record: a durable decision with context, alternatives, and consequences. |
| **TRD (change-level)** | Technical Requirements Document for one change: `docs/trd/<date>-<change>.md`. No longer a project-level design document. |
| **Spec** | Durable acceptance criteria and evidence for one work item. |
| **PRD** | Product requirements: a living overview (product, users, functional framework, phase table, change comparison, business flow) plus one frozen document per phase. |
| **PRD phase** | One `<yyyy-mm-dd>-p<n>.md` document: scope, feature IDs, per-feature behavior/states/failure paths, and the phase flow; frozen when the next phase opens. |
| **Algorithm Note** | A manual decision document for algorithm work: problem, metric, baseline, protocol, results, verdict. No workflow skill owns it. |
| **Experiment** | A delivery/evidence work item with a diagnostic or validation lane and a pre-registered protocol. |
| **Watchdog** | A route-lead duty that checks gate, index, front-matter, board, attention, bypass, and worktree health. Not a daemon. |
| **Circuit breaker** | `normal → degraded → frozen`; leaving `frozen` requires a human ticket. |
| **Legacy** | A document, role, worklog line, or row kept for history and not rewritten. |
| **Change TRD** | See **TRD (change-level)**. |
| **SAD version pair** | `version` and `applies_to`, identical across every SAD file and matching the target version (root `VERSION`, then `scripts/version.py`). |
| **Capability routing** | The mandatory pre-planning check that reads the per-agent inventory in `.osp/capabilities.md`, matches a task by name and description, and records capability, tool, fallback, and required/optional in `.osp/plan.md`; considers MCPs, functionally non-overlapping plugins, and functionally non-overlapping skills. |
| **Capability inventory** | The generated per-agent list of installed skills, plugins, MCP servers, and CLIs in `.osp/capabilities.md` (compact) and `.osp/capabilities-full.json` (full); no domain classification. The full JSON is queried with `--find`, never read whole. |
| **Role menu** | A row in a role's `## Skills` table in `SOUL.md`; a responsibility extension, not a tool whitelist. |
| **Overlapping skill spec** | An external skill whose function OSP already absorbed; not a dependency. |
| **Skill owner** | A retained skill that runs one software-engineering phase or work type; its `SKILL.md` carries the necessary procedure inline and lists optional method recipes in `references/`. |
| **Recipe** | A method or route document under `skills/<owner>/references/` or `routes/`, listed in the owner's `## Recipes` table and loaded only when that recipe is chosen; filenames carry no `osp-` prefix. |
| **Internal contract** | A mechanism document under `skills/osp-workflow/` (worklog) loaded by path and not registered as a skill. |
| **Phase label** | The bracketed phase prefix on every registered description (`Requirements & product`, `Process & team`, `Design & refactoring`, `Testing & quality`). |
| **Decomposition decision** | The PM's `osp-tickets` call before the implement dispatch: slice or not, slice validity, coverage, and ordering. Outputs slice Spec skeletons (`slice_of: K<n>`) or behavior tickets in the item Spec; execution stays with `osp-build` (implement-spec recipe). |
| **Slice / behavior ticket** | One independent delivery unit inside a work item: a narrow complete path with its own criteria and verification, fitting one fresh builder context. Each slice's engineer handoff opens its own fresh window in the item worktree; never a per-slice K number, branch, or worktree. Formerly "child Spec" (skeleton keys `parent:` / `parent_branch`, now `slice_of:` / `item_branch`); the item's main Spec was the "parent Spec", now the item Spec (ADR 2026-12-17 slice terminology). Real parent/child work items keep their names. |
