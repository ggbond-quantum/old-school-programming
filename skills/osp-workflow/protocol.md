# OSP shared stage contract

> Shared contract, not a skill. Owns the stage pipeline every delivery route
> follows plus the Orca adapter, handoff links and budget, lead-role
> assignment, worker order, and trigger intake; routes declare only their
> stage-specific gates. The chain is **router -> PM**, then
> **PM -> specialist**. Dispatch mechanics: `../osp-dispatch/SKILL.md`.

## Shared stage pipeline

Every delivery route (Feature, Bug, Experiment, MVP) runs these steps unless
it explicitly opts out:

1. **Intake and placement** — triage records type/size/owner; framing gate and
   capability routing pass; the router pre-creates the item branch
   (`feat/K<n>-<slug>`) and one worktree before the PM handoff — one delivery
   work item = one branch = one worktree.
2. **Problem definition** — the worker lead runs `osp-problem-definition` as
   the single client interface (batched grill rounds, eight-category census);
   a detailed request is evidence, not confirmation. A UI-bearing request
   includes its UI design details (screens, states, interactions, visual
   direction, asset and engine constraints) in the same rounds; confirmed
   details land in the Spec `## UI design`. A skip request is a recorded risk;
   the stage stays `blocked`.
3. **Design** — the design specialist produces the artifact the route requires
   (TRD/SAD, algorithm note, or protocol); the requirement commit lands before
   design starts (`delivery-git.md`). UI design details stay with the PM, not
   the design specialist.
4. **Implementation** — the engineer delivers runnable steps with real
   evidence, TDD where the route requires it, including UI implementation from
   the Spec and, when the Spec requires it, game-engine operation, game-asset
   management, and 3D modeling.
5. **Review** — an independent reviewer reviews the uncommitted worktree
   against the requirement commit; Blocker/High returns batched findings to
   the producing worker. No self-review (`review.md`).
6. **Commit batch** — after the reviewer passes, the PM runs the post-review
   batch in `delivery-git.md` order; one request per commit, each naming its
   producing role. Workers do not commit.
7. **Merge and accept** — the router merges after the client approves the
   merge ticket (below); the PM never merges.
8. **Writeback** — board, state, worklog, and docs index are reconciled
   (below).
9. **Close** — the done gate and item reconciliation run (below).

## Orca adapter (the only multi-agent adapter)

Orca is the only supported multi-agent adapter; OSP has no interaction modes.
Orca unavailable: report the blocker and stop; the item stays `blocked`
([ADR 2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)).

- Placement: one work item = one Orca workspace /worktree = one branch
  `feat/K<n>-<slug>`, created by the AM before the PM handoff.

### Handoffs

- AM -> PM and PM -> specialist: `orca handoff` with a bounded brief (goal,
  evidence, files, stop condition, and the absolute `## Working directory` —
  Orca opens bot chats in the bot's default workspace, so the brief carries
  the placement and the receiver cd-s there first).

### Events and triggers

- `.osp/triggers.jsonl` and `.osp/events.jsonl` are the durable intake; Orca
  notifications are transport, not a second state store. The AM drains
  `route=am|ticket` triggers and opens attention tickets; a bot never opens a
  ticket directly.
- No `client_interaction` field, no `direct` / `relay` mode, no PM-as-router
  duplication, no invented Orca receipt, no new adapter without a new ADR.

## Stage handoff

- The handoff is the route lead's `@` message plus the primary-document path,
  the stage checklist, and the next role's task brief. No separate handoff
  file; a fresh session continues from the primary document, worklog, and
  lead's message, not old chat.
- Exactly two links: **router -> PM** and **PM -> specialist**, each an Orca
  bot handoff.
- One session window handles one work item — never a second item into an
  existing window, never a worker started for the target role; the router
  never sends to a delivery specialist. Failed handoff: see Recovery in
  `../osp-dispatch/SKILL.md`.

## Stage convergence and handoff budget

- Design-stage convergence: sub-steps produce deltas (the change TRD's
  `## Downstream deltas` or the route's delta list), not downstream edits;
  one pass per document, one writer each.
- Handoff budget [advisory; no script]: a role is dispatched at most twice
  per stage — one initial dispatch and one batched revision; consecutive
  skills for one owner share a dispatch. A third dispatch requires a named
  new decision or a client ticket.
- Review findings batch into the single revision brief; never re-dispatch
  per finding. The `osp-triage` attention budget counts client touches; this
  budget counts agent dispatches — separate budgets.

## Lead roles (assignment)

| Route family | **Router** | **Worker lead** |
|---|---|---|
| Delivery: feature, bug, experiment, mvp | `am` — intake and type/size grading, the item branch/worktree, trigger drain, the merge queue, close after the client gate | `pm` — route execution from framing to the done signal, specialist dispatch, the review loop, the delivery commits |

- **Architecture and Algorithm** — teaching-review skills, not routes; the
  `architect` and `algo-designer` invoke them to critique a diagram or
  pseudocode. No work item, no lead role.
- Mechanical checks stay in the gate scripts; reviewer and client gates stay
  independent. No lead accepts its own work; the PM cannot sign the
  reviewer's evidence.

Role duty detail lives in the role packages (`roles/<id>/SOUL.md`) and the
owning skills: intake and grading in `../osp-triage/SKILL.md`, the commit
flow in `delivery-git.md`, review in `review.md`, worklog discipline in
`worklog.md`, dispatch mechanics in `../osp-dispatch/SKILL.md`.

## Worker order

```text
PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM
```

The PM is the only task dispatcher in the worker layer: specialists never
dispatch each other; the router never dispatches a delivery specialist. The
PM picks the designer (`architect` for architecture content, `algo-designer`
for algorithm content; no design content means a recorded designer waiver in
`.osp/plan.md`).

Worker rules live in their owners: no client channel and no worker commits
(`delivery-git.md`), gate-derived worklogs via `scripts/osp_events.py`
(`worklog.md`), the reviewer's uncommitted-worktree review against
`base:<req-sha>` (`review.md`), PM ownership of UI design details
(`roles/pm/SOUL.md`), and engineer implementation including UI, game-engine
operation, game-asset management, and 3D modeling
(`roles/engineer/SOUL.md`).

## Triggers, threads, and channels

- Every external event enters via `python scripts/osp_trigger.py ingest` into
  `.osp/triggers.jsonl`; the script never edits source files, the inbox, or
  the board.
- A **thread** is the event stream for one work item or external thread;
  records carry `thread`; workers subscribe to their item's thread — shared
  events, not point-to-point.
- A **channel** is an adapter supplying `source` and `channel`; the route
  lead routes external events, delivery items speak through the PM, a worker
  never talks to a channel it does not own.
- Fast path: `osp_trigger.py` checks source, duplicate external id, item
  state, human-required, then routes `worker | am | ticket | drop`; the lead
  drains `route=am|ticket` at SessionStart, dispatch, checkpoints.
- Full-duplex: a mid-run instruction is ingested as `kind=instruction` and
  queued on the thread; the lead acknowledges, the worker is not killed and
  picks it up at its next checkpoint or a bounded message. Scope/acceptance
  changes are re-triaged as tickets. The brief carries the latest events.

## Capability routing

Before dispatch, the router reads `.osp/capabilities.md` (from
`scripts/osp_capabilities.py`; entries carry name/description and a
`required|optional` mark) and matches the stage's capabilities. Missing
required capability: `BLOCKED: missing` — blocked until installed or waived
by the route. Serena is optional:
when present, symbol queries precede whole-file reads
(`skills/serena/SKILL.md`); the fallback is file reads + grep.

## Merge and accept

- The router is the only merger; the worker lead's done signal precedes the
  merge request.
- The client approves the merge ticket; the router runs
  `scripts/osp_merge_gate.py check`, then merges `--no-ff` locally. No
  self-merge, no merge without the approved ticket.

## Writeback and close

- The commit gate derives delivery worklog records and board done notes;
  decision records go through `scripts/osp_events.py`, which refreshes the
  docs index on merge; the router runs `osp_docs_index.py check` at
  checkpoints.
- The router closes the board row only after the client's accepting result
  and writeback; state and worklog agree with the board.

## Done gate and item

- A slice (`slice_of: K<n>`) closes only after the item verifies it;
  the item's criteria stay authoritative (slice rules:
  `../osp-tickets/SKILL.md`).
- The item closes only when every slice is done and its own `- [ ]`
  criteria are checked.