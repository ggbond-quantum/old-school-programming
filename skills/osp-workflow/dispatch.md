# OSP dispatch and handoff (shared contract)

> Shared contract, not a skill: Orca adapter, placement, stage handoff and
> budget, worker order, presentation, triggers/threads/channels, size-history
> switching, dispatch mechanics ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).

## Orca adapter (the only multi-agent adapter)

Orca is the only supported multi-agent adapter; OSP has no interaction modes.
Orca unavailable: report the blocker and stop; the item stays `blocked`
([ADR 2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)).

- Placement: one work item = one Orca workspace /worktree = one branch
  `feat/K<n>-<slug>`, created by the AM before the PM handoff.

### Handoffs

- AM -> PM and PM -> specialist: `orca handoff` with a bounded brief (goal,
  evidence, files, stop condition).

### Events and triggers

- `.osp/triggers.jsonl` and `.osp/events.jsonl` are the durable intake; Orca
  notifications are transport, not a second state store. The AM drains
  `route=am|ticket` triggers and opens attention tickets; a bot never opens a
  ticket directly.
- No `client_interaction` field, no `direct` / `relay` mode, no PM-as-router
  duplication, no invented Orca receipt, no new adapter without a new ADR.

## Placement self-check (required)

Every role receiving an Orca handoff runs the placement self-check before any
stage work:

1. Workspace maps to the item: correct repository and work-item branch
   (`feat/K<n>-<slug>` and type variants), never `main`.
2. Missing worktree/branch: ask the user whether to create it with
   `orca worktree create` (workspace `K<n>-<slug>`, explicit branch); never
   create silently. Wrong checkout: switch, or ask the user.
3. Record the outcome in the role worklog; the router pre-creates, this
   self-check is the fallback (receipt per Hard rules).

## Stage handoff

- The handoff is the route lead's `@` message plus the primary-document path,
  the stage checklist, and the next role's task brief. No separate handoff
  file; a fresh session continues from the primary document, worklog, and
  lead's message, not old chat.
- Exactly two links: **router -> PM** and **PM -> specialist**, each an Orca
  bot handoff.
- One session window handles one work item — never a second item into an
  existing window, never a worker started for the target role; the router
  never sends to a delivery specialist. A failed handoff stops the item:
  `blocked`, recorded, reported — no worker or self-execution fallback.

## Stage convergence and handoff budget

- A design stage may end with convergence: sub-steps produce deltas (the
  change TRD's `## Downstream deltas` or the route's delta list), not
  downstream edits; one pass per document (Spec sync, PRD sync,
  change-TRD/SAD finalization, review), one writer each.
- Handoff budget [advisory; no script]: the worker lead dispatches a role at
  most twice per stage — one initial dispatch and one batched revision;
  consecutive skills for one owner in a stage share a dispatch. A third
  dispatch requires a named new decision or a client ticket.
- Review findings are batched into the single revision brief; never
  re-dispatch per finding. Settled consequences go to their document owner;
  only missing/contradictory rules open cross-role questions. The
  `osp-triage` attention budget counts client touches; this budget counts
  agent dispatches — they are separate budgets.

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

### Router duties (`am`)

- Working directory (required): every delivery request starts with the
  client's working directory; if unnamed, ask the client before triage —
  never default to the cwd or repository root. Record
  `Project dir: <absolute path>` in `.osp/plan.md`.
- Router loop: intake (`/osp-triage`; `K<n>` -> `doing`) -> one branch and one
  worktree (`orca worktree create`, receipt per Hard rules) -> hand the whole
  item to the Product Manager (bounded brief) -> monitor (trigger drain,
  watchdog, board) -> done signal -> merge (`/osp-pr`:
  `scripts/osp_merge_gate.py check`, ticket, client approval, `--no-ff`) ->
  close after the client's accepting result and writeback (board `done`,
  `.osp/state.md`, worklog).
- Every router handoff goes to the PM bot: the handoff target is the PM, with
  no specialist routing. PM bot unreachable: record `ROUTING_GAP` and stop.
- Watchdog (`../osp-watchdog/SKILL.md`): light before every handoff, full at
  every checkpoint. Attention (`../osp-attention/SKILL.md`) owns tickets,
  slots, checkpoints, silence; delivery product questions belong to the PM.
- Prohibitions: no sourcing content or source edits; no framing/Spec/PRD
  authoring; no presenting for the PM; no approving one-way doors,
  acceptance, or scope; no self-awarded `done`; no bypassing
  commit/evidence/merge gates. Architecture and Algorithm requests are
  user-initiated with the architect or algorithm designer; the router is not
  in that path.

### Worker-lead duties (`pm`)

The PM is the worker lead for every delivery work item (`feature`, `bug`,
`experiment`, `mvp`) and the single delivery-route client interface, from
framing to the done signal. It never carries router duties.

- Placement self-check first: item worktree, item branch, `Project dir:`
  recorded; gaps backfilled via `/osp-triage` or created only after asking
  the user, never silently.
- Framing: `osp-problem-definition` as the single client interface (batched
  grill rounds until the eight-category census closes). A skip request is a
  recorded risk and keeps the stage `blocked`.
- Requirement artifact: PRD overview + phase document for T-large, otherwise
  the Spec, with checkable `- [ ]` criteria; the requirement commit lands
  before design, checked by the client's framing confirmation.
- Worker chain: design specialist (architect / algo-designer / ui-designer as
  the route requires) -> `engineer` (TDD) -> independent `reviewer`, driven by
  per-stage completion signals (worklog line + branch head + artifact paths)
  within the handoff budget above. Never read another role's package before
  dispatch; each bot reads its own SOUL.md. Failed review: batched findings
  to the producer, stage re-runs; never self-review. The PM presents client
  decisions.
- After the reviewer passes, run the post-review commit batch in
  `delivery-git.md` order; each `.osp/commit-request.json` names its producer.
  Workers do not commit. Delivery worklog records are gate-derived
  (`worklog.md`); decision records go through `scripts/osp_events.py`. Never
  hand-edit worklogs or self-accept.
- Merge: submit the merge request to the AM per
  `../osp-pr/references/merge.md`, then send the done signal (branch head,
  commit list, reviewer verdict, worklog paths). The AM is the only router —
  never schedule its merge queue, create the item branch, or close the board
  row after merge.

## Worker order

```text
PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM
```

The PM is the only task dispatcher in the worker layer: specialists never
dispatch each other; the router never dispatches a delivery specialist. The
PM picks the designer (`architect` for architecture content, `algo-designer`
for algorithm content; no design content means a recorded designer waiver in
`.osp/plan.md`).

Worker rules (every specialist):

- Delivery workers do not open a client channel in a delivery item and do not
  commit. Record your worklog after each stage through `scripts/osp_events.py`
  (gate-derived delivery records; never hand-edit the JSONL).
- `engineer`: deliver the Spec as runnable steps with real evidence.
- `reviewer`: review the **uncommitted worktree** against the requirement
  commit (`base:<req-sha>`), including untracked files, Spec criteria, and
  evidence; it never edits code or documents and never commits. Blocker/High
  withholds the batch and returns findings to the producing worker.
- `ui-designer`: joins implementation touching user interfaces, game engines,
  game assets, or 3D models, inside a stated performance budget
  (`roles/ui-designer/SOUL.md`).

## Presentation

- There is no `client_interaction` field and no interaction mode; the owner
  presents in its channel over the Orca transport. There is no relay role.
- Delivery routes: the PM is the single client interface and presents a
  specialist's prepared round verbatim; specialists never open a client
  channel — questions go to the PM. Router-level tickets: the router (`am`)
  presents.
- Own round: `proxy: false`. Prepared specialist round presented by the PM:
  `presented_by: pm`, `proxy: true`, never rewritten, reordered, or extended;
  when the owner cannot present, the lead presents verbatim
  (`presented_by: <lead id>`, `proxy: true`), never silent.
- Ask within the attention budget and an active slot
  (`../osp-attention/SKILL.md`). Files are the truth: the presenting lead
  writes the Q&A to the note/worklog; leads read files, not chat.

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

## Dispatch execution (Orca commands)

The route lead is the scheduler; Orca is transport, never the truth source —
every Orca event is written back to `.osp/` files by the sending lead. Command
shapes are pinned to Orca 1.4.x; validate with `orca orchestration --help`
before first dispatch.

### Hard rules

- Item is `doing` on `.osp/kanban.md` with a primary document, passed framing
  gate, and checkable criteria.
- Role package at `roles/<id>/SOUL.md`; worklog at
  `.osp/roles/<id>/worklog.jsonl`.
- A slice/child Spec with `parent: K<n>` is not a separate work item (no own
  K, branch, or worktree); slice sessions follow `../osp-tickets/SKILL.md`
  (fresh `--chat new` window per slice in the parent worktree, serial, one
  writer, parent verification).
- One work item: exactly one branch (`feat/`, `fix/`, `refactor/`, `exp/`, or
  `mvp/`) and one worktree; no per-role session branch and never reuse
  another item's worktree. Every handoff opens its own window (`--chat new`,
  `--item K<n>`).
- `Project dir:` recorded in `.osp/plan.md` is the repo ground truth; a
  dispatch without it is refused, never inferred from the cwd or repository
  root. Use the `orca worktree create` receipt path as-is; the receipt path is
  the placement of record.
- New triggers drained (`osp_trigger.py list --item K<n> --status new`),
  latest thread events in the brief, `route=am|ticket` handled first. Bot
  handoff when the role has an Orca bot; a worker is not a substitute. No
  bot: record `ROUTING_GAP` and stop.
- Prohibited: briefless dispatch; router-to-specialist handoff; second item
  into a window; dispatch before `Project dir:`; `worker-start` replacing a
  bot handoff; per-role worktree on `main`; worker git writes
  (`add`/`commit`/`push`/`reset`/`checkout`/`--no-verify`); merging here
  (`../osp-pr/references/merge.md`); Orca history as truth (files win).

### 1. Build the brief

```
python scripts/osp_brief.py --item K<n> --role <id> \
  --target "<one sentence>" --change "<specific behavior>" \
  --constraints "<conventions, prohibitions>" \
  --may-edit <path> [--may-edit <path>] \
  --evidence "<command + expected result>" \
  [--context .osp/context/<file>.md] \
  [--placement "worktree:<path>"] [--size T-small|T-medium|T-large] \
  --out .osp/briefs/K<n>-<id>.md
```

Prefer worklog over documents: `.osp/context/manifests/<id>.json` (`role`
plus optional `tail`, `items`, `match`; ≤20 records, zero matches refused)
replaces the default last-five tail; repeatable `--context` excerpts fill
gaps. `osp_brief.py` refuses
missing role/SOUL.md/primary document (except T-small), non-`doing` items,
bad excerpts/manifests, oversized context; never hand-write a brief.

### 2. Hand off

```
orca bot list
orca orchestration send --to bot:<name> --type handoff --item K<n> \
  --chat new --subject "<K<n> <stage> handoff>" \
  --body-file .osp/briefs/K<n>-<id>.md --json
```

`--type handoff` transfers control; `--chat new` opens the window. Record the
returned chat/message/run/dispatch ids in the worklog; bot handoff is the
only dispatch path.

### 3. Start the worker in the item worktree

When the handoff's role runs as an Orca worker:

```
orca worktree create --repo id:<repoId> --name K<n>-<slug> \
  --branch <work-item-branch> --json

orca orchestration worker-start --task <task> \
  --worktree path:<created-worktree-path> --agent <enabled-agent> \
  --item <n> --json
```

Start in the receipt's existing worktree with
`worker-start --worktree path:<path>`; keep the returned dispatch id.

### 4. Write back worker-start

```
python scripts/osp_events.py worker-start --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<task goal>" \
  --session <primary-doc> --worktree-id <created-worktree-path>
```

Appends the Orca session/worktree ids to the role worklog and writes
`dispatch=orca:run/<run>/dispatch/<dispatch>` into the board note.

### 5. Monitor

- `worker-show --dispatch <dispatch> --json`: a waiting worker
  (`observation.agentWait`) is healthy. `worker-read` for bounded output
  (store the cursor); `send --to dispatch:<dispatch>` for messages, never
  more than asked. Silence is not exit: `worker-show` distinguishes `lost`
  from `exited` before retry; never auto-retry irreversible operations.
- A worker `ask` goes to the sending lead: within authority,
  `orca orchestration reply` + `osp_events.py ask --authority within`;
  outside authority, a ticket (`--authority outside`), presented by the PM in
  delivery.
- Mid-run instructions: `osp_trigger.py ingest --item K<n> --kind instruction`
  (see Triggers above).

### 6. Write back worker-done

```
python scripts/osp_events.py worker-done --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<result>" \
  --commit <hash> --evidence "<real command output>" \
  --file <path> [--file <path>]
```

The line carries summary/files/commit/evidence; the board note records the
commit. Stopping without `worker_done` is an orphan, not a success. In the
delivery batch the PM commits after review, so worker-done carries evidence,
not a new commit.

### Parallel limits

- Delivery work is serial in the one item worktree; parallel writers mean
  decompose or split. Across items, attention slots are the limit. The
  same-file rule is a pre-check, not a lease: the merge gate re-checks the
  diff against the current integration head.
- After any merge, every other active branch targeting the same integration
  branch is stale; refresh it onto the new head before its first pass.

### Recovery

- On route-lead restart: `python scripts/osp_events.py recover`, then
  `orca orchestration run-list` / `worker-list`; adopt or close every orphan
  and correct recorded session ids and slots from files.
- Orca unavailable or a failed bot handoff: the item stays `blocked`,
  reported — no sequential fallback, no worker substitute
  ([ADR 2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)).

## Size history and route switching

Re-grade at intake, after product definition, after target design, at MVP
child decomposition (Bug: also after framing/RED root cause; Experiment:
after protocol/instrument GREEN). Any role may raise a signal; the worker
lead re-grades via `../osp-triage/triage.md`, recording `size_history` in the
primary document front-matter and worklog. Upgrade preserves committed
artifacts, switching at the next stage boundary: T-small -> T-medium adds
missing living-doc/Spec work; T-medium -> T-large stops before implementation,
entering the refactor lane. Downgrade only before target design (Experiment:
before protocol freeze; Bug: before architecture design). MVP child
Feature/Bug cannot be T-large; re-decompose the parent.

## Child handoffs (pointers)

- Slices (Feature/Bug/MVP) use the unified slice session model:
  `../osp-tickets/SKILL.md`.
- Bug children (Experiment child, Feature scope-change child, derived Bug,
  duplicate): `skills/osp-bug/SKILL.md`. Experiment children (Feature spike,
  Bug diagnostic, standalone): `skills/osp-experiment/SKILL.md`.