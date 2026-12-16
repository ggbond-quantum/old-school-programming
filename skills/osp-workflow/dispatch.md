# OSP dispatch and handoff (shared contract)

> Shared contract, not a skill. Owns task handoff and dispatch: the Orca
> adapter, placement, the stage handoff, the handoff budget, worker order,
> presentation assignment, triggers/threads/channels, size-history route
> switching, and the dispatch execution mechanics. The Orca adapter merged
> into this file
> ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).
> Role packages are persona-only (`roles/<id>/SOUL.md`); the router and
> worker-lead duty detail lives here, and every operating procedure lives in
> `skills/osp-*/SKILL.md`.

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
- Failed-handoff and Orca-unavailable behavior: `## Stage handoff` and
  `### Recovery` below own it.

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

Placement follows the `orca worktree create` receipt per the Hard rules below.
The router pre-creates the item workspace before the PM handoff; every receiving
role's self-check is the fallback. If Orca is unavailable, the host creates the
workspace and the self-check is the only gate.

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
- Agent handoff budget [advisory — the worker lead's checklist enforces it;
  no script]: the worker lead dispatches a role at most twice per stage — one
  initial dispatch and one batched revision. Consecutive skills for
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
process; the duty detail is below.

| Route family | **Router** | **Worker lead** |
|---|---|---|
| Delivery: feature, bug, experiment, mvp | `am` — intake and type/size grading, the item branch/worktree, trigger drain, the merge queue, close after the client gate | `pm` — route execution from framing to the done signal, specialist dispatch, the review loop, the delivery commits |

- **Architecture and Algorithm** — teaching-review skills, not routes. The
  `architect` and `algo-designer` invoke them to critique a diagram or
  pseudocode; they create no work item and have no lead role.
- Mechanical checks stay in `osp_commit_gate`, `osp_merge_gate`, and the
  scripts; the reviewer and the client gates stay independent. No lead accepts
  its own work; the PM cannot sign the reviewer's evidence.

### Router duties (`am`)

- Working directory (required): every delivery request starts with the
  client's working directory. If the client did not name one, ask the client
  for one before triage; never default to the current directory or the
  repository root. Record `Project dir: <absolute path>` in `.osp/plan.md` and
  keep it for the session.
- Router loop: intake (`/osp-triage` for type, family, size, decision class,
  attention budget, links, and capabilities; create `K<n>`, move it to
  `doing`) -> one branch and one worktree (`orca worktree create`; the receipt
  path is the placement of record; there is no per-role session branch) ->
  hand the whole item to the Product Manager (the brief carries the item,
  type, size, project dir, branch/worktree receipt, and primary document) ->
  monitor (drain `route=am|ticket` triggers, watchdog at checkpoints, truthful
  board/state) -> done signal -> merge (`/osp-pr` merge mode:
  `scripts/osp_merge_gate.py check`, mandatory merge ticket, client approval,
  `--no-ff`) -> close after the client's accepting result and writeback (board
  row `done`, `.osp/state.md`, worklog via `scripts/osp_events.py`).
- Every router handoff goes to the PM bot, never to a specialist: the handoff
  target is the PM, with no specialist routing and no specialist dispatch. If
  the PM bot is unreachable, record `ROUTING_GAP` and stop. The router
  pre-creates the item workspace before the handoff; the receiving role's
  placement self-check is the fallback.
- Watchdog duty: run the watchdog contract (`../osp-watchdog/SKILL.md`) before
  every handoff (light) and at every checkpoint (full). It is a duty, not a
  daemon; the contract owns the circuit semantics, repairs, failure recording,
  the weekly review, and cleanup/reinstall.
- Attention: use the attention contract (`../osp-attention/SKILL.md`) for
  ticket creation, slots, checkpoints, silence, and the router's
  immediate-interruption conditions. Delivery product questions belong to the
  PM; the router records only the structured router-level conclusion.
- Prohibitions: no sourcing content (no requirement, architecture, algorithm,
  or code decisions and no source edits); no framing, Spec, or PRD authoring;
  no presenting on the PM's behalf; no approving one-way doors, acceptance, or
  scope; no self-awarded `done`; no bypassing the commit, evidence, or merge
  gates; no treating Orca state as truth (files are the truth). Architecture
  and Algorithm requests are user-initiated with the architect or algorithm
  designer; the router is not in that path.

Router checklist (before leaving the role):

- [ ] Every delivery work item has a type, family, size, account owner, and one
      worker lead.
- [ ] The item has one branch and one worktree; the PM handoff succeeded.
- [ ] The PM's done signal and reviewer verdict are on file before the merge.
- [ ] The board, state, and worklog agree on the item id.
- [ ] The worklog two-commit checklist (`worklog.md`) ran at each checkpoint;
      AM state commits (`chore(state):`) and docs-only commits stay unblocked
      when it slips.

### Worker-lead duties (`pm`)

The PM is the worker lead for every delivery work item (`feature`, `bug`,
`experiment`, `mvp`) and the single delivery-route client interface: it owns
the item from framing to the done signal — the requirement artifact,
specialist dispatch, the review loop, the commit batch, and the worklog. It
never carries router duties. Architecture and Algorithm items are
user-initiated with the architect or algorithm designer; they are not PM-led
delivery items.

- Placement self-check first (above): the session sits in the item worktree on
  the item branch with `Project dir:` recorded in `.osp/plan.md`; anything
  missing is backfilled via `/osp-triage` or created only after asking the
  user, via `orca worktree create`, never silently.
- Framing: run the framing conversation as the single client interface with
  `osp-problem-definition` (batched grill rounds until the eight-category
  census closes); a detailed request is evidence, not a substitute for client
  confirmation. A skip request is a recorded risk and keeps the stage
  `blocked`.
- Requirement artifact: the PRD overview and phase document for T-large,
  otherwise the Spec alone, with checkable `- [ ]` criteria. Commit it before
  design starts (the requirement commit) and record the client's framing
  confirmation as its check.
- Worker chain order: design specialist (architect, algo-designer, ui-designer
  as the route requires) -> `engineer` for TDD -> independent `reviewer`.
- Completion-signal-driven chain: each stage's worker signals completion (a
  worklog line plus a message carrying the branch head and artifact paths);
  dispatch the next stage only on that signal, within the handoff budget
  ("Stage convergence and handoff budget" above).
- Do not read other roles' packages before dispatching them; each bot reads
  its own SOUL.md before working.
- Review loop: a failed review returns to the producing worker with the
  batched findings and the stage re-runs; never self-review. Client decisions
  are presented by the PM.
- After the reviewer passes, run the post-review commit batch in the order
  defined by `delivery-git.md`. Each `.osp/commit-request.json` names the
  producing role; workers do not commit.
- Worklog discipline: delivery records are derived by the commit gate (the
  two-commit checklist in `worklog.md`); decision records go through
  `scripts/osp_events.py`. Never hand-edit worklog files. Never self-accept;
  the reviewer and client gates always stand.
- Merge: submit the branch merge request to the AM under the client-approval
  rule in `../osp-pr/references/merge.md`. After the merge, send the done
  signal to the router (branch head, commit list, reviewer verdict, worklog
  paths).
- Boundaries: the AM is the only router — never schedule its merge queue,
  create the item branch, or close the board row after merge. Never accept
  your own work; the independent reviewer and the client gates still apply.

Worker-lead checklist (before leaving the role):

- [ ] The placement self-check ran; anything missing was backfilled via
      `/osp-triage` and committed
- [ ] At least one batched grill round (or a recorded parent framing),
      presented by the PM; the eight-category census is closed; the client
      confirmed the problem statement before any building
- [ ] The requirement artifact is committed before design (requirement
      commit); the criteria are checkable and carry the client's framing
      confirmation
- [ ] The worker chain ran in order: design -> engineer -> reviewer, driven by
      per-stage completion signals within the handoff budget; a failed review
      was batched and re-run; no other role's package was read before dispatch
- [ ] The post-review commit batch ran per `delivery-git.md`; each request
      names the producing role
- [ ] Every worker worklog record exists (derived by the commit gate or
      written via `scripts/osp_events.py`); the merge request went to the AM
      under the client-approval rule; the done signal carries the branch head,
      commits, and reviewer verdict
- [ ] Scope boundaries stated explicitly (in / out)

## Worker order

Inside a delivery item the worker order is:

```text
PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM
```

- The PM is the only task dispatcher in the worker layer: every specialist
  dispatch (design, implementation, review, revision) is sent by the PM;
  specialists never dispatch each other, and the router never dispatches a
  delivery specialist.
- The PM chooses the design specialist: `architect` for architecture content,
  `algo-designer` for algorithm content. An item with no design content records
  the designer waiver in `.osp/plan.md`.
- The engineer implements only after the design artifact exists; the reviewer
  reviews the worktree and returns the verdict to the PM.
- The PM is the only client interface and the only committer; the router merges
  and closes.

Worker rules (every specialist):

- Delivery workers (`engineer`, `reviewer`, and the design specialists) do not
  open a client channel in a delivery item and do not commit; the PM presents
  the client round and owns the post-review commit batch.
- Record your worklog after each stage through `scripts/osp_events.py`
  (delivery records are derived by the commit gate; never hand-edit the
  JSONL).
- The `engineer` delivers the Spec as runnable steps with real evidence; when
  the Serena MCP is present, query or edit symbols before reading whole files
  (`skills/serena/SKILL.md`); the fallback is file reads + grep.
- The `reviewer` reviews the **uncommitted worktree** against the requirement
  commit (`base:<req-sha>`), including untracked files, the Spec criteria, and
  the evidence; it never edits code or documents and never commits. A
  Blocker/High verdict withholds the batch and returns the findings to the
  producing worker.
- The `ui-designer` joins implementation work that touches user interfaces,
  game engines, game assets, or 3D models, always inside a stated performance
  budget. Its duties: UI design (screens, states, transitions, and interaction
  contracts the engineer can implement directly); game-engine operation (scene
  setup, prefabs, UI wiring, and build checks in the project's engine);
  game-asset management (naming, folder layout, import settings, and budget
  tracking for art and audio assets); 3D modeling (meshes, materials, and
  rigging prepared for engine import). `osp-prd` and `osp-spec` are read-only
  inputs; `osp-codebase-design` is the only skill that produces throwaway UI
  work. Engine, 3D, and asset tooling are native capabilities (MCP servers,
  CLI tools), not OSP skills: declare them in the capability list, never
  reimplement them. Screens and states are documented before assets are
  produced; asset budgets (poly, texture, memory) are stated and checked;
  engine changes are verified with a build or scene check; the worklog is
  written back with files and evidence.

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
  the Q&A to the note/worklog; leads read files, not another agent's chat. The
  attention contract (tickets, slots, checkpoints, silence) is
  `../osp-attention/SKILL.md`.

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

## Dispatch execution (Orca commands)

The execution mechanics for the contracts above, merged from the former
`osp-triage` dispatch reference (ADR 2026-12-16 follow-up).

The route lead remains the scheduler; Orca is the transport, never the truth
source. Every Orca event is written back to `.osp/` files by the sending lead.
The two-link handoff chain and its failure behavior: `## Stage handoff` above.

### Hard rules

- The item is `doing` on `.osp/kanban.md` with a primary document; the framing
  gate passed and the document has checkable criteria.
- The sending lead is correct: the router sends only to the PM; the PM sends
  only to a specialist. A specialist is never the router's target.
- The role package exists in the OSP bundle at `roles/<id>/` (`SOUL.md`;
  operating procedures live in `skills/osp-*/SKILL.md`); its worklog is
  `.osp/roles/<id>/worklog.jsonl`. A host project does not need a project-level
  `roles/` directory.
- A slice or child Spec with `parent: K<n>` is not a separate work item: no
  own K, branch, or worktree. Each slice's engineer handoff opens a fresh
  window (`--chat new`) in the parent item's worktree per the slice session
  model (`../osp-tickets/SKILL.md`); slices run serially, one writer per
  worktree, and the parent verification runs after each slice.
- One work item has exactly one branch (`feat/`, `fix/`, `refactor/`, `exp/`, or
  `mvp/`) and one worktree. The router creates both before the PM handoff; no
  per-role session branch and never reuse another item's worktree.
- One session window handles one work item: every handoff opens its own window
  with `--chat new` and `--item K<n>`; never deliver a second item into an
  existing window or continue another item's chat.
- `Project dir:` (the project path) is recorded in `.osp/plan.md` as the repo
  ground truth; a dispatch without it is refused, never inferred from the cwd or
  the repository root. Worktree placement follows Orca's own project settings:
  read the created path from the `orca worktree create` receipt and use it
  as-is; the receipt path is the placement of record. OSP never second-guesses
  drives, roots, or base paths.
- New triggers are drained (`osp_trigger.py list --item K<n> --status new`) and
  the latest thread events are in the brief; `route=am|ticket` triggers are
  handled before dispatch.
- When the target role has an Orca bot, use the Orca handoff. A worker is not a
  substitute for a bot handoff; if the role has no Orca bot, record
  `ROUTING_GAP` and stop.
- One writer per worktree; never dispatch two stages that touch the same file.
- Validate the installed Orca surface with `orca orchestration --help` before
  the first dispatch of a session; the command shapes below are pinned to
  1.4.x.
- Prohibited: dispatch without a brief; router-to-specialist handoff; a second
  item delivered into an existing session window; dispatch
  before `Project dir:` is recorded; `worker-start` as a substitute for a bot
  handoff; a per-role worktree based on `main`; worker `git add`, `commit`,
  `push`, `reset`, `checkout`, or `--no-verify`; merging here (the `osp-pr` merge recipe,
  `../osp-pr/references/merge.md`, owns it); treating Orca history as truth (files win).

### 1. Build the brief

```
python scripts/osp_brief.py --item K<n> --role <id> \
  --target "<one sentence>" --change "<specific behavior>" \
  --constraints "<conventions, prohibitions>" \
  --may-edit <path> [--may-edit <path>] \
  --evidence "<command + expected result>" \
  [--context .osp/context/<file>.md] [--context .osp/context/<file>.md] \
  [--placement "worktree:<path>"] [--size T-small|T-medium|T-large] \
  --out .osp/briefs/K<n>-<id>.md
```

The brief embeds the role persona (`SOUL.md`); operating procedures live in
the skills. **Prefer worklog entries over documents**: select records via
`.osp/context/manifests/<id>.json` (`role` plus optional `tail`, `items`,
`match`; ≤20 records, zero matches refused); a selection replaces the default
last-five tail. Records render with evidence and their `files` paths. Documents
only fill what the log cannot answer — pass them as repeatable `--context`
excerpts. The builder refuses a missing role, missing SOUL.md, missing primary
document (except T-small), non-`doing` item, out-of-`.osp/context/` excerpt,
invalid or over-budget manifest, and oversized context. Never hand-write a brief
that skips these checks.

### 2. Hand off (preferred) or create the run and task

```
orca bot list
orca orchestration send --to bot:<name> --type handoff --item K<n> \
  --chat new --subject "<K<n> <stage> handoff>" \
  --body-file .osp/briefs/K<n>-<id>.md --json
```

`--type handoff` makes the bot take over; `--chat new` opens the session
window. Record the chat and message ids in the worklog.

If the setup runs the role as an Orca worker instead, create a run and one task:

```
orca orchestration run-create --objective "<item + goal>" --json
orca orchestration task-create --run <run> --spec-file <brief> \
  --task-title "<item> <role>" --json
```

One Run may host several tasks of the same work item. Record the returned
`run` and `task` ids; they are the keys for every later command.

### 3. Start the worker in the item worktree

```
orca worktree create --repo id:<repoId> --name K<n>-<slug> \
  --branch <work-item-branch> --json

orca orchestration worker-start --task <task> \
  --worktree path:<created-worktree-path> --agent <enabled-agent> \
  --item <n> --json
```

`<work-item-branch>` is the item's own branch (`feat/K<n>-<slug>`,
`fix/K<n>-<slug>`, `refactor/K<n>-<slug>`, `exp/K<n>-<slug>`, or
`mvp/K<n>-<slug>`), never `main`. Start the worker in the receipt's existing
worktree with `worker-start --worktree path:<path>`. Keep the returned
dispatch id.

### 4. Write back worker-start

```
python scripts/osp_events.py worker-start --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<task goal>" \
  --session <primary-doc> --worktree-id <created-worktree-path>
```

This appends the Orca session id and the worktree id to the role worklog and
writes `dispatch=orca:run/<run>/dispatch/<dispatch>` into the board note.

### 5. Monitor

- `orca orchestration worker-show --dispatch <dispatch> --json` — state and
  `observation.agentWait`; a waiting worker is healthy, not failed.
- `orca orchestration worker-read --dispatch <dispatch> --source auto --limit
  <n>` — bounded output; store the cursor with the dispatch id.
- `orca orchestration send --to dispatch:<dispatch> --subject "..." --body
  "..."` — handoff or question; never more than the worker asked for.
- A worker `ask` goes to the sending lead: within authority answer with
  `orca orchestration reply` and record it (`osp_events.py ask --authority
  within`); outside authority open a ticket (`--authority outside`). In a
  delivery item the PM presents it to the client; a specialist never opens its
  own client channel.
- A new instruction while the worker runs is ingested with `osp_trigger.py
  ingest --item K<n> --kind instruction`; the sending lead queues it on the
  thread and sends a bounded message. A scope change opens a ticket; the worker
  is not killed.
- Silence and elapsed time are not proof of exit; use `worker-show` to
  distinguish `lost` from `exited` before any retry. Never auto-retry an
  irreversible operation.

### 6. Write back worker-done

```
python scripts/osp_events.py worker-done --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<result>" \
  --commit <hash> --evidence "<real command output>" \
  --file <path> [--file <path>]
```

The line carries summary/files/commit/evidence; the board note records the
commit. A worker that stops without `worker_done` is an orphan, not a success.
In the delivery batch flow the worker reports files and evidence and the PM
commits after review, so a worker-done carries the evidence, not a new commit.

### Parallel limits

- Delivery work is serial in the one item worktree; a route that needs parallel
  writers is a signal to decompose or split.
- Across work items, the attention slots are the limit, not the agent count.
- The same-file rule is a pre-check, not a lease: the merge gate re-checks the
  diff against the current integration head.
- After any merge, every other active branch targeting the same integration
  branch is stale; refresh it onto the new head before its first pass.

### Recovery

- On route-lead restart run `python scripts/osp_events.py recover`, then
  `orca orchestration run-list` / `worker-list`; adopt or close every orphan and
  correct the recorded Orca session ids and slots from files.
- If Orca is unavailable, report the blocker to the user and stop; the item
  stays `blocked` until Orca returns. There is no sequential fallback
  ([ADR 2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)).
- A failed bot handoff stops the item (`blocked`) and reports; never start a
  worker in its place.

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