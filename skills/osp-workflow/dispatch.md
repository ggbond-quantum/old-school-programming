# OSP dispatch and handoff (shared contract)

> Shared contract, not a skill. Owns task handoff and dispatch: the Orca
> adapter, placement, the stage handoff, the handoff budget, worker order,
> presentation assignment, triggers/threads/channels, and size-history route
> switching. The Orca adapter merged into this file
> ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).
> Role-duty detail lives in the role packages (`roles/am/`, `roles/pm/`), not
> here.

## Orca adapter (the only multi-agent adapter)

OSP has no interaction modes. The host agent runs the workflow. When Orca is
available, it is the only supported multi-agent adapter; when it is not, the
same chain runs in one host session and no mode label is recorded.

### Placement

- One work item = one Orca workspace/worktree = one branch
  `feat/K<n>-<slug>`.
- The AM creates the workspace before the PM handoff and records the receipt.
- The PM and every specialist work in that worktree; a specialist never creates
  a second workspace for the same item.

### Handoffs

- AM -> PM: `orca handoff` with a bounded brief (goal, evidence, files, stop
  condition).
- PM -> specialist: `orca handoff` with the same brief shape.
- A failed handoff is not retried through a worker shell; stop and report the
  failure.
- If Orca is unavailable, the host runs the stage itself; this is a fallback,
  not a mode.

### Events and triggers

- `.osp/triggers.jsonl` and `.osp/events.jsonl` remain the durable intake.
  Orca notifications are transport, not a second state store.
- The AM drains `route=am|ticket` triggers and opens attention tickets; a bot
  never opens a ticket directly.

### Prohibitions

- No `client_interaction` field and no `direct`/`relay` mode.
- No PM-as-router duplication; the AM is always the router.
- No invented Orca receipt; read the tool receipt.
- No new adapter without a new ADR.

## Placement self-check (required)

Every role that receives a stage — by Orca handoff or by a host fallback — runs
the placement self-check first, before any stage work:

1. Verify the session's workspace maps to the work item: the correct repository
   and the work-item branch (`feat/K<n>-<slug>` and its type variants), never
   `main`.
2. If the worktree or the work-item branch is missing, ask the user whether to
   create it with `orca worktree create` (workspace name `K<n>-<slug>`, explicit
   branch name). Never create a worktree or a branch silently.
3. If the session sits on the wrong checkout (for example the main checkout),
   switch to the item's workspace, or ask the user when it cannot switch.
4. Record the outcome in the role worklog.

The item's workspace is an Orca worktree whose placement follows Orca's own
project settings; the `orca worktree create` receipt is the truth, and OSP never
validates drives or roots. The router pre-creates the item workspace before the
PM handoff; every receiving role's self-check is the fallback. If Orca is
unavailable, the host creates the workspace and the self-check is the only gate.

## Stage handoff

- The handoff is the route lead's `@` message plus the primary-document path,
  the stage checklist, and the next role's task brief.
- The handoff chain has exactly two links: **router -> PM** and **PM ->
  specialist**. Each is an Orca handoff delivered with
  `orca orchestration send --to bot:<name> --type handoff --item K<n> --chat
  new --subject ... --body-file <brief> --json`. The bot takes over in its own
  chat. One session window handles one work item — the sender never delivers a
  second item into an existing window. The sender must never start
  a worker for that role. The router never sends to a delivery specialist.
- A failed handoff stops the item: mark it `blocked`, record the failure, and
  report to the client. There is no worker or self-execution fallback.
- No separate handoff file; the primary document and worklog are the truth.
- A fresh role session must be able to continue from the primary document, the
  worklog, and the handing lead's message without reading old chat.

## Stage convergence and handoff budget

- A route may define a convergence stage at the end of a design stage. Design
  sub-steps produce deltas; they do not edit downstream living documents. The
  deltas accumulate in the change TRD's `## Downstream deltas` section or the
  route's named delta list.
- Convergence is one pass per document: one Spec sync, one PRD sync, one
  change-TRD/SAD finalization, and one review. Each document still has one
  writer.
- Agent handoff budget: the worker lead dispatches a role at most twice per
  stage — one initial dispatch and one batched revision. Consecutive skills for
  the same owner in one stage run in the same dispatch. A third dispatch
  requires a named new decision or a client ticket; it is not a worker-lead
  judgment call.
- The worker lead batches every review finding into the single revision brief;
  it does not re-dispatch a role per finding or per document consequence.
- A document owner applies a consequence already settled by a confirmed rule
  and records the source. Only a missing or contradictory rule opens a
  cross-role question.
- The `osp-triage` attention budget counts client touches; this handoff budget
  counts agent dispatches. They are separate budgets.

## Lead roles (assignment)

OSP has two lead roles. The **route lead** is whoever owns the current route's
process; the duty detail lives in the role packages (`roles/am/`, `roles/pm/`).

| Route family | **Router** | **Worker lead** |
|---|---|---|
| Delivery: feature, bug, experiment, mvp | `am` — intake and type/size grading, the item branch/worktree, trigger drain, the merge queue, close after the client gate | `pm` — route execution from framing to the done signal, specialist dispatch, the review loop, the delivery commits |

- **Architecture and Algorithm** — teaching-review skills, not routes. The
  `architect` and `algo-designer` invoke them to critique a diagram or
  pseudocode; they create no work item and have no lead role.
- Mechanical checks stay in `osp_commit_gate`, `osp_merge_gate`, and the
  scripts; the reviewer and the client gates stay independent. No lead accepts
  its own work; the PM cannot sign the reviewer's evidence.

## Worker order

Inside a delivery item the worker order is:

```text
PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM
```

- The PM chooses the design specialist: `architect` for architecture content,
  `algo-designer` for algorithm content. An item with no design content records
  the designer waiver in `.osp/plan.md`.
- The engineer implements only after the design artifact exists; the reviewer
  reviews the worktree and returns the verdict to the PM.
- The PM is the only client interface and the only committer; the router merges
  and closes.

## Presentation

- There is no `client_interaction` field and no interaction mode. The owner
  presents in its channel; the Orca adapter supplies the transport.
  There is no relay role.
- **Delivery routes** (`feature`, `bug`, `experiment`, `mvp`): the **worker lead
  (PM)** is the single client interface for requirement, design-consequence,
  review-outcome, and scope questions, and presents a specialist's prepared
  round verbatim. A specialist never opens a client channel; its questions go to
  the PM.
- **Router-level tickets** (branch/workspace, merge approval, blocked item): the
  **router (`am`)** presents.
- The owner's own round is `proxy: false`; a prepared specialist round presented
  by the PM is `presented_by: pm`, `proxy: true`, and may not be rewritten,
  reordered, or extended. When the owner cannot present, the route lead presents
  verbatim with `presented_by: <lead id>`, `proxy: true`; never silent.
- The role asks within the item's attention budget and an active slot; the route
  lead reserves/releases slots. Files are the truth: the presenting lead writes
  the Q&A to the note/worklog; leads read files, not another agent's chat.

## Triggers, threads, and channels

- Every external event enters through `python scripts/osp_trigger.py ingest` and
  is appended to `.osp/triggers.jsonl`; the script never edits source files, the
  inbox, or the board.
- A **thread** is the event stream for one work item or external thread (PR, IM
  topic, CI run). Records carry `thread`; a worker subscribes to its work item's
  thread and parallel workers see the same events, not point-to-point messages.
- A **channel** is an adapter (Trae chat, IM, GitHub, CI, scheduler) supplying
  `source` and `channel`. The route lead is the router for external events and
  intake; delivery items speak through the PM, and a worker never talks to an
  external channel it does not own.
- **Fast path**: `osp_trigger.py` checks source, duplicate external id, item
  state, and human-required, then routes `worker | am | ticket | drop`; the route
  lead drains `route=am|ticket` at SessionStart, dispatch, and checkpoints.
- **Full-duplex**: an instruction that arrives while a worker runs is ingested as
  `kind=instruction` and queued on the thread; the route lead acknowledges it and
  the worker is not killed, picking it up at its next checkpoint or through a
  bounded message. An instruction that changes scope or acceptance is re-triaged
  as a ticket, not appended. The route lead includes the latest thread events in
  the bounded worker brief.

## Size history and route switching

Re-grade only at intake, after product definition, after target design, at MVP
child decomposition (Bug also after framing and after the RED root cause;
Experiment after protocol and after instrument GREEN). Any role may raise a
signal; the worker lead re-grades with `../osp-triage/triage.md` and records
`size_history` in the primary document front-matter and the worklog.

Upgrade preserves committed artifacts and switches at the next stage boundary:
T-small -> T-medium adds the missing living-doc/Spec work; T-medium -> T-large
stops before implementation and enters the refactor lane. Downgrade is allowed
only before target design starts (Experiment: before protocol freeze; Bug:
before architecture design). An MVP child Feature or Bug cannot be T-large;
re-decompose the parent.

## Child handoffs (pointers)

- Bug children (Experiment child, Feature scope-change child, derived Bug,
  duplicate): the links, caps, and wake conditions are owned by
  `skills/osp-bug/SKILL.md` and `skills/osp-bug/routes/bug-agile.md`.
- Experiment children (Feature spike, Bug diagnostic, standalone): owned by
  `skills/osp-experiment/SKILL.md` and its routes.