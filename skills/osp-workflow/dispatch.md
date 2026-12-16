# OSP dispatch and handoff (shared contract)

> Shared contract, not a skill: owns the Orca adapter, placement, stage handoff
> and budget, worker order, presentation,
> triggers/threads/channels, size-history switching, and dispatch mechanics
> ([ADR
> 2026-12-16](../../docs/adr/2026-12-16- osp-workflow
> -theme-reorganization.md)). Role packages are persona-only
> ( `roles/<id>/SOUL.md` ); procedures live in `skills/osp-*/SKILL.md`. Generic
> Orca CLI mechanics (executable resolution, syntax,
> error/retry semantics): the official Orca skills — `ORCA skills get orca-cli`
> and `ORCA skills get orchestration`.

## Orca adapter (the only multi-agent adapter)

Orca is the only supported multi-agent adapter; OSP has no interaction modes. If
Orca is unavailable, report the blocker to the user and stop; the item stays
`blocked` ([ADR 2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)).

- Placement: one work item = one Orca workspace /worktree = one branch
  `feat/K<n>-<slug>`. The AM creates the workspace before the
PM handoff and records the receipt; every role works in that worktree.

### Handoffs

- AM -> PM and PM -> specialist: `orca handoff` with a bounded brief (goal,
  evidence, files, stop condition).
Failure/Orca-unavailable behavior: `## Stage handoff` and `### Recovery`.

### Events and triggers

- `.osp/triggers.jsonl` and `.osp/events.jsonl` are the durable intake; Orca
  notifications are transport, not a second state
store. The AM drains `route=am|ticket` triggers and opens attention tickets; a
bot never opens a ticket directly.
- No `client_interaction` field, no `direct` / `relay` mode, no PM-as-router
  duplication (the AM is always the router), no invented
Orca receipt (read the tool receipt), no new adapter without a new ADR.

## Placement self-check (required)

Every role receiving an Orca handoff runs the placement self-check before any
stage work:

1. The session's workspace maps to the item: correct repository and work-item
   branch ( `feat/K<n>-<slug>` and type variants), never
`main`.
2. Missing worktree/branch: ask the user whether to create it with
   `orca worktree create` (workspace `K<n>-<slug>`, explicit
branch); never create silently. Wrong checkout: switch, or ask the user.
3. Record the outcome in the role worklog. The router pre-creates the workspace;
   this self-check is the fallback, and placement
follows the `orca worktree create` receipt (Hard rules below).

## Stage handoff

- The handoff is the route lead's `@` message plus the primary-document path, the
  stage checklist, and the next role's task brief.
No separate handoff file: a fresh session continues from the primary document,
the worklog, and the lead's message, not old chat.
- Exactly two links: ** router -> PM ** and ** PM -> specialist **, each an Orca
  bot handoff ( `### 2. Hand off` ).
One session window handles one work item — the sender never delivers a second
item into an existing window, never starts a worker for the target role; the
router never sends to a delivery specialist. A failed handoff stops the item:
`blocked`, recorded, reported — no worker or self-execution fallback.

## Stage convergence and handoff budget

- A route may end a design stage with a convergence stage: design sub-steps
  produce deltas (the change TRD's
`## Downstream deltas` or the route's named delta list), not downstream edits;
convergence is one pass per document — one Spec sync, one PRD sync, one
change-TRD/SAD finalization, one review — each document keeps one writer.
- Handoff budget [advisory — the worker lead's checklist enforces it; no script]:
  the worker lead dispatches a role
at most twice per stage — one initial dispatch and one batched revision;
consecutive skills for one owner in a stage share a dispatch. A third dispatch
requires a named new decision or a client ticket; it is not a worker-lead
judgment call.
- Every review finding is batched into the single revision brief; never
  re-dispatch per finding or per document consequence. A
settled consequence is applied by its document owner with the source recorded;
only a missing or contradictory rule opens a cross-role question. The
`osp-triage` attention budget counts client touches; this budget counts agent
dispatches — they are separate budgets.

## Lead roles (assignment)

| Route family | **Router** | **Worker lead** |
|---|---|---|
| Delivery: feature, bug, experiment, mvp | `am` — intake and type/size grading, the item branch/worktree, trigger drain, the merge queue, close after the client gate | `pm` — route execution from framing to the done signal, specialist dispatch, the review loop, the delivery commits |

- **Architecture and Algorithm** — teaching-review skills, not routes; the
  `architect` and `algo-designer` invoke them to critique
a diagram or pseudocode. No work item, no lead role.
- Mechanical checks stay in `osp_commit_gate`, `osp_merge_gate`, and the scripts;
  reviewer and client gates stay independent. No
lead accepts its own work; the PM cannot sign the reviewer's evidence.

### Router duties (`am`)

- Working directory (required): every delivery request starts with the client's
  working directory; if unnamed, ask the client
before triage — never default to the cwd or repository root. Record
`Project dir: <absolute path>` in `.osp/plan.md` for the session.
- Router loop: intake ( `/osp-triage`: type, family, size, decision class,
  attention budget, links, capabilities; `K<n>` ->
`doing` ) -> one branch and one worktree ( `orca worktree create`, receipt per
Hard rules) -> hand the whole item to the Product Manager (brief: item, type,
size, project dir, branch/worktree receipt, primary document) -> monitor
(trigger drain, watchdog, truthful board) -> done signal -> merge ( `/osp-pr`:
`scripts/osp_merge_gate.py check`, merge ticket, client approval, `--no-ff` ) ->
close after the client's accepting result and writeback (board `done`,
`.osp/state.md`, worklog).
- Every router handoff goes to the PM bot: the handoff target is the PM, with
  no specialist routing and no specialist dispatch. PM
bot unreachable: record `ROUTING_GAP` and stop.
- Watchdog ( `../osp-watchdog/SKILL.md` ): light before every handoff, full at
  every checkpoint; it owns circuit semantics, repairs,
failure recording, weekly review, cleanup/reinstall. Attention (
`../osp-attention/SKILL.md` ) owns tickets, slots, checkpoints, silence,
interruption conditions; delivery product questions belong to the PM — the
router records only the router-level conclusion.
- Prohibitions: no sourcing content or source edits; no framing/Spec/PRD
  authoring; no presenting for the PM; no approving one-way
doors, acceptance, or scope; no self-awarded `done`; no bypassing
commit/evidence/merge gates; no treating Orca state as truth. Architecture and
Algorithm requests are user-initiated with the architect or algorithm designer;
the router is not in that path.

Router checklist: type/family/size/owner and one worker lead recorded; one
branch and one worktree, PM handoff succeeded; done signal and reviewer verdict
on file before merge; board/state/worklog agree on the item id; worklog
two-commit checklist ( `worklog.md` ) ran at checkpoints.

### Worker-lead duties (`pm`)

The PM is the worker lead for every delivery work item ( `feature`, `bug`,
`experiment`, `mvp` ) and the single delivery-route client interface: it owns
the item from framing to the done signal — requirement artifact, specialist
dispatch, review loop, commit batch, worklog. It never carries router duties.
Architecture and Algorithm items are user-initiated with the architect or
algorithm designer, not PM-led.

- Placement self-check first: item worktree, item branch, `Project dir:` recorded;
  gaps backfilled via `/osp-triage` or created
only after asking the user ( `orca worktree create` ), never silently.
- Framing: `osp-problem-definition` as the single client interface (batched grill
  rounds until the eight-category census closes);
a detailed request is evidence, not confirmation. A skip request is a recorded
risk and keeps the stage `blocked`.
- Requirement artifact: PRD overview + phase document for T-large, otherwise the
  Spec, with checkable `- [ ]` criteria; the
requirement commit lands before design, checked by the client's framing
confirmation.
- Worker chain: design specialist (architect / algo-designer / ui-designer as the
  route requires) -> `engineer` (TDD) ->
independent `reviewer`, driven by per-stage completion signals (worklog line +
message with branch head and artifact paths) within the handoff budget above.
Never read another role's package before dispatch; each bot reads its own
SOUL.md. A failed review returns batched findings to the producer and the stage
re-runs; never self-review. The PM presents client decisions.
- After the reviewer passes, run the post-review commit batch in `delivery-git.md`
  order; each `.osp/commit-request.json` names
its producer. Workers do not commit. Worklog: delivery records are gate-derived
( `worklog.md` ); decision records go through `scripts/osp_events.py`. Never
hand-edit worklogs or self-accept.
- Merge: submit the merge request to the AM per `../osp-pr/references/merge.md`,
  then send the done signal (branch head, commit
list, reviewer verdict, worklog paths). The AM is the only router — never
schedule its merge queue, create the item branch, or close the board row after
merge.

Worker-lead checklist: placement self-check ran, gaps committed; grill
presented, census closed, client confirmed the problem statement;
requirement commit before design with checkable criteria; worker chain in order
within budget, failed review batched and re-run; post-review batch per
`delivery-git.md` with named producers; worklog records exist, merge request to
the AM, done signal carries head/commits/verdict; scope in/out stated.

## Worker order

```text
PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM
```

- The PM is the only task dispatcher in the worker layer: specialists never
  dispatch each other; the router never dispatches a
delivery specialist. The PM picks the designer ( `architect` for architecture
content, `algo-designer` for algorithm content; no design content means a
recorded designer waiver in `.osp/plan.md` ). The engineer implements only after
the design artifact exists; the reviewer returns the verdict to the PM. The PM
is the only client interface and committer; the router merges and closes.

Worker rules (every specialist):

- Delivery workers do not open a client channel in a delivery item and
  do not commit; the PM presents the client round and owns
the post-review commit batch. Record your worklog after each stage through
`scripts/osp_events.py` (gate-derived delivery records; never hand-edit the
JSONL).
- `engineer`: deliver the Spec as runnable steps with real evidence; with the
  Serena MCP present, query/edit symbols before
whole-file reads ( `skills/serena/SKILL.md` ); fallback is file reads + grep.
- `reviewer`: review the ** uncommitted worktree ** against the requirement commit
  ( `base:<req-sha>` ), including untracked files,
Spec criteria, and evidence; it never edits code or documents and never commits.
Blocker/High withholds the batch and returns findings to the producing worker.
- `ui-designer`: joins implementation touching user interfaces, game engines, game
  assets, or 3D models, inside a stated
performance budget (screens before assets, asset budgets, build/scene check;
details in `roles/ui-designer/SOUL.md` ). `osp-prd` / `osp-spec` are read-only
inputs; `osp-codebase-design` owns throwaway UI work; engine/3D/asset tooling is
native capability (MCP/CLI) — declare it, never reimplement.

## Presentation

- There is no `client_interaction` field and no interaction mode; the owner
  presents in its channel over the Orca transport.
There is no relay role.
- Delivery routes: the worker lead (PM) is the single client interface for
  requirement, design-consequence, review-outcome, and
scope questions and presents a specialist's prepared round verbatim; a
specialist never opens a client channel — its questions go to the PM.
Router-level tickets (branch/workspace, merge approval, blocked item): the
router ( `am` ) presents.
- Own round: `proxy: false`. A prepared specialist round presented by the PM:
  `presented_by: pm`, `proxy: true`, never rewritten,
reordered, or extended; when the owner cannot present, the lead presents
verbatim ( `presented_by: <lead id>`, `proxy: true` ), never silent.
- Ask within the attention budget and an active slot (the lead reserves/releases;
  `../osp-attention/SKILL.md` ). Files are the
truth: the presenting lead writes the Q&A to the note/worklog; leads read files,
not chat.

## Triggers, threads, and channels

- Every external event enters via `python scripts/osp_trigger.py ingest` into
  `.osp/triggers.jsonl`; the script never edits source
files, the inbox, or the board.
- A **thread** is the event stream for one work item or external thread (PR, IM
  topic, CI run); records carry `thread`, workers
subscribe to their item's thread — shared events, not point-to-point messages.
- A **channel** is an adapter (Trae chat, IM, GitHub, CI, scheduler) supplying
  `source` and `channel`; the route lead routes
external events, delivery items speak through the PM, a worker never talks to a
channel it does not own.
- Fast path: `osp_trigger.py` checks source, duplicate external id, item state,
  human-required, then routes
`worker | am | ticket | drop`; the lead drains `route=am|ticket` at
SessionStart, dispatch, checkpoints.
- Full-duplex: an instruction arriving mid-run is ingested as `kind=instruction`
  and queued on the thread; the lead acknowledges,
the worker is not killed and picks it up at its next checkpoint or a bounded
message. Scope/acceptance changes are re-triaged as tickets. The brief carries
the latest events.

## Dispatch execution (Orca commands)

The route lead is the scheduler; Orca is transport, never the truth source —
every Orca event is written back to `.osp/` files by the sending lead. Command
shapes are pinned to Orca 1.4.x; validate with `orca orchestration --help`
before the session's first dispatch. Generic CLI detail: official Orca skills.
### Hard rules

- Item is `doing` on `.osp/kanban.md` with a primary document, passed framing
  gate, and checkable criteria. Correct sender: router
sends only to the PM; PM sends only to a specialist.
- Role package exists at `roles/<id>/SOUL.md` in the OSP bundle; worklog at
  `.osp/roles/<id>/worklog.jsonl`. No project-level
`roles/` directory is needed.
- A slice/child Spec with `parent: K<n>` is not a separate work item (no own K,
  branch, or worktree). The slice session model
( `../osp-tickets/SKILL.md` ): each slice's engineer handoff opens a fresh
window ( `--chat new` ) in the parent worktree; serial slices, one writer,
parent verification after each slice.
- One work item: exactly one branch ( `feat/`, `fix/`, `refactor/`, `exp/`, or
  `mvp/` ) and one worktree, created by the router
before the PM handoff; no per-role session branch and never reuse another item's
worktree. Every handoff opens its own window ( `--chat new`, `--item K<n>` ).
- `Project dir:` recorded in `.osp/plan.md` is the repo ground truth; a dispatch
  without it is refused, never inferred from the
cwd or repository root. Use the `orca worktree create` receipt path as-is; the
receipt path is the placement of record. OSP never second-guesses drives, roots,
or base paths.
- New triggers drained ( `osp_trigger.py list --item K<n> --status new` ), latest
  thread events in the brief, `route=am|ticket`
handled first. Bot handoff when the role has an Orca bot; a worker is not a
substitute. No bot: record `ROUTING_GAP` and stop.
- One writer per worktree; never dispatch two stages that touch the same file.
- Prohibited: dispatch without a brief; router-to-specialist handoff; a second
  item into an existing window; dispatch before
`Project dir:` is recorded; `worker-start` substituting a bot handoff; a
per-role worktree based on `main`; worker `git add` / `commit` / `push` /
`reset` / `checkout` / `--no-verify`; merging here (
`../osp-pr/references/merge.md` owns it); Orca history as truth (files win).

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

The brief embeds the role persona. Prefer worklog entries over documents: select
via `.osp/context/manifests/<id>.json` ( `role` plus optional `tail`, `items`,
`match`; ≤20 records, zero matches refused), replacing the default last-five
tail; repeatable `--context` excerpts fill only what the log cannot answer.
`osp_brief.py` validates this mechanically (missing role/SOUL.md/primary
document except T-small, non- `doing` item, bad excerpt/manifest, oversized
context are refused); never hand-write a brief that skips these checks.

### 2. Hand off

```
orca bot list
orca orchestration send --to bot:<name> --type handoff --item K<n> \
  --chat new --subject "<K<n> <stage> handoff>" \
  --body-file .osp/briefs/K<n>-<id>.md --json
```

`--type handoff` transfers control; `--chat new` opens the window. Record the
returned chat, message, run, and dispatch ids in the worklog — keys for every
later command. Bot handoff is the only dispatch path.

### 3. Start the worker in the item worktree

When the handoff's role runs as an Orca worker:

```
orca worktree create --repo id:<repoId> --name K<n>-<slug> \
  --branch <work-item-branch> --json

orca orchestration worker-start --task <task> \
  --worktree path:<created-worktree-path> --agent <enabled-agent> \
  --item <n> --json
```

`<work-item-branch>` is the item's own branch ( `feat/`, `fix/`, `refactor/`,
`exp/`, or `mvp/K<n>-<slug>` ), never `main`. Start in the receipt's existing
worktree with `worker-start --worktree path:<path>`; keep the returned dispatch
id.

### 4. Write back worker-start

```
python scripts/osp_events.py worker-start --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<task goal>" \
  --session <primary-doc> --worktree-id <created-worktree-path>
```

Appends the Orca session/worktree ids to the role worklog and writes
`dispatch=orca:run/<run>/dispatch/<dispatch>` into the board note.

### 5. Monitor

- `worker-show --dispatch <dispatch> --json`: a waiting worker (
  `observation.agentWait` ) is healthy, not failed. `worker-read` for
bounded output (store the cursor); `send --to dispatch:<dispatch>` for messages
— never more than the worker asked for. Silence is not proof of exit:
`worker-show` distinguishes `lost` from `exited` before any retry; never
auto-retry an irreversible operation.
- A worker `ask` goes to the sending lead: within authority, answer via
  `orca orchestration reply` and record it
( `osp_events.py ask --authority within` ); outside authority open a ticket (
`--authority outside` ). In delivery the PM presents it; a specialist never
opens a client channel.
- Mid-run instructions: `osp_trigger.py ingest --item K<n> --kind instruction`,
  queued on the thread, bounded message; a scope
change opens a ticket; the worker is not killed.

### 6. Write back worker-done

```
python scripts/osp_events.py worker-done --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<result>" \
  --commit <hash> --evidence "<real command output>" \
  --file <path> [--file <path>]
```

The line carries summary/files/commit/evidence; the board note records the
commit. A worker stopping without `worker_done` is an orphan, not a success. In
the delivery batch flow the worker reports files and evidence and the PM commits
after review, so worker-done carries evidence, not a new commit.

### Parallel limits

- Delivery work is serial in the one item worktree; needing parallel writers is a
  signal to decompose or split. Across items,
attention slots are the limit, not the agent count. The same-file rule is a
pre-check, not a lease: the merge gate re-checks the diff against the current
integration head.
- After any merge, every other active branch targeting the same integration branch
  is stale;
refresh it onto the new head before its first pass.

### Recovery

- On route-lead restart: `python scripts/osp_events.py recover`, then
  `orca orchestration run-list` / `worker-list`; adopt or
close every orphan and correct recorded session ids and slots from files.
- Orca unavailable: report the blocker and stop; the item stays `blocked` until
  Orca returns — no sequential fallback ([ADR
2026-12-16](../../docs/adr/2026-12-16-orca-only-transport.md)). A failed bot
handoff stops the item ( `blocked` ) and reports; never start a worker in its
place.

## Size history and route switching

Re-grade only at intake, after product definition, after target design, at MVP
child decomposition (Bug also after framing and the RED root cause; Experiment
after protocol and instrument GREEN). Any role may raise a signal; the worker
lead re-grades with `../osp-triage/triage.md` and records `size_history` in the
primary document front-matter and the worklog. Upgrade preserves committed
artifacts and switches at the next stage boundary: T-small -> T-medium adds the
missing living-doc/Spec work; T-medium -> T-large stops before implementation
and enters the refactor lane. Downgrade only before target design starts
(Experiment: before protocol freeze; Bug: before architecture design). An MVP
child Feature/Bug cannot be T-large; re-decompose the parent.

## Child handoffs (pointers)

- Bug children (Experiment child, Feature scope-change child, derived Bug,
  duplicate): `skills/osp-bug/SKILL.md` and its routes.
Experiment children (Feature spike, Bug diagnostic, standalone):
`skills/osp-experiment/SKILL.md` and its routes.

