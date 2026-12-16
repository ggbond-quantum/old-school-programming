# OSP dispatch and handoff (shared contract)

> Shared contract, not a skill. Owns task handoff and dispatch: the Orca
> adapter, placement, the stage handoff and budget, worker order, presentation,
> triggers/threads/channels, size-history switching, and the dispatch mechanics
> ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).
> Role packages are persona-only (`roles/<id>/SOUL.md`); router and worker-lead
> duty detail lives here, operating procedures in `skills/osp-*/SKILL.md`.
> Generic Orca CLI mechanics (executable resolution, command syntax, error and
> retry semantics) live in the official Orca skills: `ORCA skills get orca-cli`
> and `ORCA skills get orchestration`.

## Orca adapter (the only multi-agent adapter)

OSP has no interaction modes. Orca is the only supported multi-agent adapter.
If Orca is unavailable, report the blocker to the user and stop; the item stays
`blocked` ([ADR 2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)).

### Placement

- One work item = one Orca workspace/worktree = one branch `feat/K<n>-<slug>`.
- The AM creates the workspace before the PM handoff and records the receipt.
- The PM and every specialist work in that worktree; a specialist never creates
  a second workspace for the same item.

### Handoffs

- AM -> PM and PM -> specialist: `orca handoff` with a bounded brief (goal,
  evidence, files, stop condition).
- Failed-handoff and Orca-unavailable behavior: `## Stage handoff` and
  `### Recovery` below own it.

### Events and triggers

- `.osp/triggers.jsonl` and `.osp/events.jsonl` are the durable intake; Orca
  notifications are transport, not a second state store.
- The AM drains `route=am|ticket` triggers and opens attention tickets; a bot
  never opens a ticket directly.

### Prohibitions

- No `client_interaction` field and no `direct`/`relay` mode.
- No PM-as-router duplication; the AM is always the router.
- No invented Orca receipt; read the tool receipt.
- No new adapter without a new ADR.

## Placement self-check (required)

Every role that receives an Orca handoff runs the placement self-check first,
before any stage work:

1. Verify the session's workspace maps to the work item: the correct repository
   and the work-item branch (`feat/K<n>-<slug>` and its type variants), never
   `main`.
2. If the worktree or branch is missing, ask the user whether to create it with
   `orca worktree create` (workspace name `K<n>-<slug>`, explicit branch name).
   Never create a worktree or a branch silently.
3. On the wrong checkout (for example the main checkout), switch to the item's
   workspace, or ask the user when it cannot switch.
4. Record the outcome in the role worklog.

The router pre-creates the item workspace before the PM handoff; every
receiving role's self-check is the fallback. Placement follows the
`orca worktree create` receipt per the Hard rules below.

## Stage handoff

- The handoff is the route lead's `@` message plus the primary-document path,
  the stage checklist, and the next role's task brief.
- The chain has exactly two links: **router -> PM** and **PM -> specialist**,
  each an Orca bot handoff (command shape: `### 2. Hand off` below). One session
  window handles one work item — the sender never delivers a second item into
  an existing window.
- The sender must never start a worker for that role; the router never sends to
  a delivery specialist.
- A failed handoff stops the item: mark it `blocked`, record the failure, and
  report to the client. There is no worker or self-execution fallback.
- No separate handoff file; a fresh role session must be able to continue from
  the primary document, the worklog, and the handing lead's message without
  reading old chat.

## Stage convergence and handoff budget

- A route may define a convergence stage at the end of a design stage. Design
  sub-steps produce deltas, not downstream edits; deltas accumulate in the
  change TRD's `## Downstream deltas` section or the route's named delta list.
- Convergence is one pass per document: one Spec sync, one PRD sync, one
  change-TRD/SAD finalization, and one review. Each document still has one
  writer.
- Agent handoff budget [advisory — the worker lead's checklist enforces it;
  no script]: the worker lead dispatches a role at most twice per stage — one
  initial dispatch and one batched revision. Consecutive skills for the same
  owner in one stage run in the same dispatch. A third dispatch requires a
  named new decision or a client ticket; it is not a worker-lead judgment call.
- The worker lead batches every review finding into the single revision brief;
  it does not re-dispatch a role per finding or per document consequence.
- A document owner applies a consequence already settled by a confirmed rule
  and records the source. Only a missing or contradictory rule opens a
  cross-role question.
- The `osp-triage` attention budget counts client touches; this handoff budget
  counts agent dispatches. They are separate budgets.

## Lead roles (assignment)

| Route family | **Router** | **Worker lead** |
|---|---|---|
| Delivery: feature, bug, experiment, mvp | `am` — intake and type/size grading, the item branch/worktree, trigger drain, the merge queue, close after the client gate | `pm` — route execution from framing to the done signal, specialist dispatch, the review loop, the delivery commits |

- **Architecture and Algorithm** — teaching-review skills, not routes. The
  `architect` and `algo-designer` invoke them to critique a diagram or
  pseudocode; they create no work item and have no lead role.
- Mechanical checks stay in `osp_commit_gate`, `osp_merge_gate`, and the
  scripts; the reviewer and client gates stay independent. No lead accepts its
  own work; the PM cannot sign the reviewer's evidence.

### Router duties (`am`)

- Working directory (required): every delivery request starts with the client's
  working directory; if unnamed, ask the client before triage — never default
  to the current directory or the repository root. Record
  `Project dir: <absolute path>` in `.osp/plan.md` and keep it for the session.
- Router loop: intake (`/osp-triage`: type, family, size, decision class,
  attention budget, links, capabilities; create `K<n>`, move it to `doing`) ->
  one branch and one worktree (`orca worktree create`; receipt rules in Hard
  rules below) -> hand the whole item to the Product Manager (brief: item,
  type, size, project dir, branch/worktree receipt, primary document) ->
  monitor (drain `route=am|ticket` triggers, watchdog at checkpoints, truthful
  board/state) -> done signal -> merge (`/osp-pr` merge mode:
  `scripts/osp_merge_gate.py check`, merge ticket, client approval, `--no-ff`)
  -> close after the client's accepting result and writeback (board row `done`,
  `.osp/state.md`, worklog via `scripts/osp_events.py`).
- Every router handoff goes to the PM bot: the handoff target is the PM, with
  no specialist routing and no specialist dispatch. If the PM bot is
  unreachable, record `ROUTING_GAP` and stop.
- Watchdog: run the contract (`../osp-watchdog/SKILL.md`) before every handoff
  (light) and at every checkpoint (full); it owns the circuit semantics,
  repairs, failure recording, weekly review, and cleanup/reinstall.
- Attention: `../osp-attention/SKILL.md` owns tickets, slots, checkpoints,
  silence, and the router's immediate-interruption conditions. Delivery product
  questions belong to the PM; the router records only the structured
  router-level conclusion.
- Prohibitions: no sourcing content (requirement, architecture, algorithm, or
  code decisions; no source edits); no framing, Spec, or PRD authoring; no
  presenting on the PM's behalf; no approving one-way doors, acceptance, or
  scope; no self-awarded `done`; no bypassing the commit, evidence, or merge
  gates; no treating Orca state as truth. Architecture and Algorithm requests
  are user-initiated with the architect or algorithm designer; the router is
  not in that path.

Router checklist (before leaving the role):

- [ ] Type, family, size, account owner, and one worker lead recorded
- [ ] One branch and one worktree; the PM handoff succeeded
- [ ] PM done signal and reviewer verdict on file before the merge
- [ ] Board, state, and worklog agree on the item id
- [ ] Worklog two-commit checklist (`worklog.md`) ran at each checkpoint

### Worker-lead duties (`pm`)

The PM is the worker lead for every delivery work item (`feature`, `bug`,
`experiment`, `mvp`) and the single delivery-route client interface: it owns
the item from framing to the done signal — the requirement artifact,
specialist dispatch, the review loop, the commit batch, and the worklog. It
never carries router duties. Architecture and Algorithm items are
user-initiated with the architect or algorithm designer, not PM-led delivery
items.

- Placement self-check first (above): the session sits in the item worktree on
  the item branch with `Project dir:` recorded; anything missing is backfilled
  via `/osp-triage` or created only after asking the user, via
  `orca worktree create`, never silently.
- Framing: run `osp-problem-definition` as the single client interface (batched
  grill rounds until the eight-category census closes); a detailed request is
  evidence, not a substitute for client confirmation. A skip request is a
  recorded risk and keeps the stage `blocked`.
- Requirement artifact: the PRD overview and phase document for T-large,
  otherwise the Spec alone, with checkable `- [ ]` criteria. Commit it before
  design starts (the requirement commit) with the client's framing confirmation
  as its check.
- Worker chain: design specialist (architect, algo-designer, ui-designer as the
  route requires) -> `engineer` for TDD -> independent `reviewer`, driven by
  per-stage completion signals (a worklog line plus a message carrying the
  branch head and artifact paths) within the handoff budget ("Stage convergence
  and handoff budget" above). Do not read other roles' packages before
  dispatching them; each bot reads its own SOUL.md.
- Review loop: a failed review returns to the producing worker with the batched
  findings and the stage re-runs; never self-review. Client decisions are
  presented by the PM.
- After the reviewer passes, run the post-review commit batch in the order
  defined by `delivery-git.md`; each `.osp/commit-request.json` names the
  producing role. Workers do not commit.
- Worklog: delivery records are derived by the commit gate (two-commit
  checklist in `worklog.md`); decision records go through
  `scripts/osp_events.py`. Never hand-edit worklog files or self-accept; the
  reviewer and client gates always stand.
- Merge: submit the branch merge request to the AM under the client-approval
  rule in `../osp-pr/references/merge.md`; then send the done signal to the
  router (branch head, commit list, reviewer verdict, worklog paths).
- Boundaries: the AM is the only router — never schedule its merge queue,
  create the item branch, or close the board row after merge.

Worker-lead checklist (before leaving the role):

- [ ] Placement self-check ran; gaps backfilled via `/osp-triage` and committed
- [ ] Batched grill round (or recorded parent framing) presented by the PM;
      census closed; client confirmed the problem statement before building
- [ ] Requirement commit before design; criteria checkable and carry the
      client's framing confirmation
- [ ] Worker chain ran in order within the handoff budget; a failed review was
      batched and re-run; no other role's package read before dispatch
- [ ] Post-review batch per `delivery-git.md`; each request names its producer
- [ ] Worklog records exist; merge request went to the AM; done signal carries
      branch head, commits, and reviewer verdict
- [ ] Scope boundaries stated explicitly (in / out)

## Worker order

Inside a delivery item the worker order is:

```text
PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM
```

- The PM is the only task dispatcher in the worker layer: specialists never
  dispatch each other, and the router never dispatches a delivery specialist.
- The PM chooses the design specialist: `architect` for architecture content,
  `algo-designer` for algorithm content. An item with no design content records
  the designer waiver in `.osp/plan.md`.
- The engineer implements only after the design artifact exists; the reviewer
  returns the verdict to the PM. The PM is the only client interface and the
  only committer; the router merges and closes.

Worker rules (every specialist):

- Delivery workers (`engineer`, `reviewer`, design specialists) do not open a
  client channel in a delivery item and do not commit; the PM presents the
  client round and owns the post-review commit batch.
- Record your worklog after each stage through `scripts/osp_events.py`
  (delivery records are derived by the commit gate; never hand-edit the JSONL).
- The `engineer` delivers the Spec as runnable steps with real evidence; when
  the Serena MCP is present, query or edit symbols before reading whole files
  (`skills/serena/SKILL.md`); the fallback is file reads + grep.
- The `reviewer` reviews the **uncommitted worktree** against the requirement
  commit (`base:<req-sha>`), including untracked files, the Spec criteria, and
  the evidence; it never edits code or documents and never commits. A
  Blocker/High verdict withholds the batch and returns the findings to the
  producing worker.
- The `ui-designer` joins implementation that touches user interfaces, game
  engines, game assets, or 3D models, always inside a stated performance
  budget: UI design (screens, states, transitions, interaction contracts),
  engine operation (scenes, prefabs, wiring, build checks), asset management
  (naming, layout, import settings, budgets), and 3D modeling for engine
  import. `osp-prd` and `osp-spec` are read-only inputs; `osp-codebase-design`
  owns throwaway UI work. Engine/3D/asset tooling is native capability (MCP
  servers, CLI tools) — declare it in the capability list, never reimplement.
  Document screens before producing assets, state and check asset budgets,
  verify engine changes with a build or scene check, and write back files and
  evidence.

## Presentation

- There is no `client_interaction` field and no interaction mode. The owner
  presents in its channel; the Orca adapter supplies the transport.
  There is no relay role.
- **Delivery routes** (`feature`, `bug`, `experiment`, `mvp`): the **worker lead
  (PM)** is the single client interface for requirement, design-consequence,
  review-outcome, and scope questions, and presents a specialist's prepared
  round verbatim. A specialist never opens a client channel; its questions go
  to the PM.
- **Router-level tickets** (branch/workspace, merge approval, blocked item): the
  **router (`am`)** presents.
- The owner's own round is `proxy: false`; a prepared specialist round presented
  by the PM is `presented_by: pm`, `proxy: true`, and may not be rewritten,
  reordered, or extended. When the owner cannot present, the route lead presents
  verbatim with `presented_by: <lead id>`, `proxy: true`; never silent.
- Ask within the item's attention budget and an active slot; the route lead
  reserves/releases slots. Files are the truth: the presenting lead writes the
  Q&A to the note/worklog; leads read files, not another agent's chat. The
  attention contract is `../osp-attention/SKILL.md`.

## Triggers, threads, and channels

- Every external event enters through `python scripts/osp_trigger.py ingest`
  into `.osp/triggers.jsonl`; the script never edits source files, the inbox,
  or the board.
- A **thread** is the event stream for one work item or external thread (PR, IM
  topic, CI run). Records carry `thread`; a worker subscribes to its item's
  thread and parallel workers see the same events, not point-to-point messages.
- A **channel** is an adapter (Trae chat, IM, GitHub, CI, scheduler) supplying
  `source` and `channel`. The route lead routes external events; delivery items
  speak through the PM, and a worker never talks to a channel it does not own.
- **Fast path**: `osp_trigger.py` checks source, duplicate external id, item
  state, and human-required, then routes `worker | am | ticket | drop`; the
  route lead drains `route=am|ticket` at SessionStart, dispatch, and checkpoints.
- **Full-duplex**: an instruction arriving while a worker runs is ingested as
  `kind=instruction` and queued on the thread; the route lead acknowledges it,
  the worker is not killed and picks it up at its next checkpoint or through a
  bounded message. A scope or acceptance change is re-triaged as a ticket, not
  appended. The lead includes the latest thread events in the worker brief.

## Dispatch execution (Orca commands)

The route lead remains the scheduler; Orca is the transport, never the truth
source — every Orca event is written back to `.osp/` files by the sending lead.
The command shapes below are pinned to Orca 1.4.x; validate the installed
surface with `orca orchestration --help` before the first dispatch of a session.
Generic CLI usage and error semantics: the official Orca skills (see header).

### Hard rules

- The item is `doing` on `.osp/kanban.md` with a primary document; the framing
  gate passed and the document has checkable criteria.
- The sending lead is correct: the router sends only to the PM; the PM sends
  only to a specialist. A specialist is never the router's target.
- The role package exists in the OSP bundle at `roles/<id>/` (`SOUL.md`); its
  worklog is `.osp/roles/<id>/worklog.jsonl`. A host project needs no
  project-level `roles/` directory.
- A slice or child Spec with `parent: K<n>` is not a separate work item: no own
  K, branch, or worktree. The slice session model (`../osp-tickets/SKILL.md`):
  each slice's engineer handoff opens a fresh window (`--chat new`) in the
  parent item's worktree; slices run serially, one writer per worktree, with
  parent verification after each slice.
- One work item has exactly one branch (`feat/`, `fix/`, `refactor/`, `exp/`, or
  `mvp/`) and one worktree, created by the router before the PM handoff; no
  per-role session branch and never reuse another item's worktree.
- One session window handles one work item: every handoff opens its own window
  with `--chat new` and `--item K<n>`; never deliver a second item into an
  existing window or continue another item's chat.
- `Project dir:` is recorded in `.osp/plan.md` as the repo ground truth; a
  dispatch without it is refused, never inferred from the cwd or the repository
  root. Read the created path from the `orca worktree create` receipt and use
  it as-is; the receipt path is the placement of record. OSP never
  second-guesses drives, roots, or base paths.
- New triggers are drained (`osp_trigger.py list --item K<n> --status new`) and
  the latest thread events are in the brief; `route=am|ticket` triggers are
  handled before dispatch.
- When the target role has an Orca bot, use the bot handoff; a worker is not a
  substitute. If the role has no Orca bot, record `ROUTING_GAP` and stop.
- One writer per worktree; never dispatch two stages that touch the same file.
- Prohibited: dispatch without a brief; router-to-specialist handoff; a second
  item delivered into an existing window; dispatch before `Project dir:` is
  recorded; `worker-start` as a substitute for a bot handoff; a per-role
  worktree based on `main`; worker `git add`, `commit`, `push`, `reset`,
  `checkout`, or `--no-verify`; merging here (`../osp-pr/references/merge.md`
  owns it); treating Orca history as truth (files win).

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

The brief embeds the role persona (`SOUL.md`). **Prefer worklog entries over
documents**: select records via `.osp/context/manifests/<id>.json` (`role` plus
optional `tail`, `items`, `match`; ≤20 records, zero matches refused); a
selection replaces the default last-five tail. Documents only fill what the log
cannot answer — repeatable `--context` excerpts. The builder refuses a missing
role, missing SOUL.md, missing primary document (except T-small), non-`doing`
item, out-of-`.osp/context/` excerpt, invalid or over-budget manifest, and
oversized context. Never hand-write a brief that skips these checks.

### 2. Hand off

```
orca bot list
orca orchestration send --to bot:<name> --type handoff --item K<n> \
  --chat new --subject "<K<n> <stage> handoff>" \
  --body-file .osp/briefs/K<n>-<id>.md --json
```

`--type handoff` makes the bot take over; `--chat new` opens the session window.
Record the returned chat, message, run, and dispatch ids in the worklog; they
are the keys for every later command. The bot handoff is the only dispatch path
(Hard rules above).

### 3. Start the worker in the item worktree

When the handoff's role runs as an Orca worker, start it in the item worktree:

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

This appends the Orca session id and worktree id to the role worklog and writes
`dispatch=orca:run/<run>/dispatch/<dispatch>` into the board note.

### 5. Monitor

- `orca orchestration worker-show --dispatch <dispatch> --json`: a waiting
  worker (`observation.agentWait`) is healthy, not failed. Use `worker-read`
  for bounded output (store the cursor) and `send --to dispatch:<dispatch>`
  for messages — never more than the worker asked for.
- A worker `ask` goes to the sending lead: within authority answer with
  `orca orchestration reply` and record it (`osp_events.py ask --authority
  within`); outside authority open a ticket (`--authority outside`). In a
  delivery item the PM presents it to the client; a specialist never opens its
  own client channel.
- A new instruction while the worker runs is ingested with `osp_trigger.py
  ingest --item K<n> --kind instruction`; the lead queues it on the thread and
  sends a bounded message. A scope change opens a ticket; the worker is not
  killed.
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
  duplicate): owned by `skills/osp-bug/SKILL.md` and its routes.
- Experiment children (Feature spike, Bug diagnostic, standalone): owned by
  `skills/osp-experiment/SKILL.md` and its routes.
