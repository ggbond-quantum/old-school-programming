---
type: sad
version: 0.4.1
applies_to: 0.4.1
---

# 06 Runtime View

> Up: [index.md](index.md) · Previous: [05 Building block view](05_building_block_view.md) · Next: [07 Deployment view](07_deployment_view.md)

This view covers four runtimes: the work-item lifecycle, the attention protocol,
the execution protocol (including Orca mapping), and failure handling with the
watchdog. Gate and attention deep-dives will move to `views/gates.md` and
`views/attention.md` in the second batch; until then, this section is the
authoritative description.

## 6.1 Work-item runtime

### Common spine

All work items share one spine:

```text
intake → framing → specify → dispatch → execute → review → accept → writeback → close
```

Types do not change the spine; they insert or replace stages.

### Seven lifecycles

| Type | Lifecycle | Type-specific gate |
|---|---|---|
| Feature | intake → framing → specify → dispatch → **RED** → implement → **GREEN** → review → accept → writeback → close | Spec readiness; merge gate |
| Bug | intake → framing → **RED (reproduce)** → fix → **GREEN (regression)** → review → accept → writeback → close | Reproduction evidence; no unrelated changes |
| Refactor | intake → framing + Refactor Spec → inventory/scan → **behavior baseline** → target design → batches → review → accept → writeback → close | Behavior baseline; refactor lens |
| Experiment | intake → framing → protocol → **instrument RED→GREEN** → run → measure → analyze → verdict → writeback → close | Pre-registration; reproducible results |
| Architecture | intake → framing → design (ADR + SAD views) → decide → propagate → close | One-way-door decision; downstream consistency |
| Algorithm | intake → framing → protocol → experiments (child `K`) → analyze → verdict → propagate → close | Human-defined metric; protocol approved before running |
| MVP | intake → problem definition → **scope** → greenfield recon → design (PRD + SAD + TRD + ADR) → review → **decision** → decomposition → foundation → child features → propagation → acceptance → writeback → close | Entry checks; SAD/PRD consistency; clean-environment quickstart; client demo |

Architecture and Algorithm have no `execute/review` code segment; their
"execution" is decision and propagation. Algorithm experiments are child work
items linked to the parent via `blocked_by`, not stuffed into the parent's
execution stage. MVP is a delivery type with a decision segment; its TDD
execution lives in its child Features, while the foundation child's smoke test
is its own RED/GREEN.

Bug rating is two-dimensional: **severity** (P0/P1/P2) drives urgency and
interruption; **size** (T-small/T-medium/T-large) drives ceremony. Re-grade at
intake, after framing, after the RED root cause (and after impact analysis for
T-large), and at child decomposition. The Bug rubric lives in
`skills/osp-triage/triage.md`.

### Stages, owners, outputs

| Stage | Owner | Output | Gate | Human involvement |
|---|---|---|---|---|
| intake | router (delivery) / decision lead | Work item (type/family/size/links/touch budget) | intake gate | No (P0 notification) |
| framing | pm (delivery worker lead) / decision lead | Confirmed framing record | framing gate | **Yes (mandatory)** |
| specify | Same | Primary document: Spec / Refactor Spec / ADR + SAD views / Algorithm Note / MVP parent Spec + PRD/SAD/TRD/ADR; delivery requirement commit | readiness gate | One-way doors only |
| dispatch | router -> PM, then PM -> specialist | Tasks + self-contained briefs | readiness gate | No |
| execute | engineer (PM-dispatched) | Worktree changes + evidence | review baseline | No |
| commit batch | pm | Requirement commit first; architecture docs, implementation docs, code, `.osp/` after review | commit gate | No |
| review | reviewer | Review verdict; the router's first pass belongs to the merge stage | merge gate | **Yes (final merge)** |
| accept | Human | Acceptance record | acceptance gate | **Yes** |
| writeback | worker lead / reviewer | Updated docs + docs index + worklog | writeback gate | No |
| close | router (decision lead for decision items) | Kanban done + closing log | done gate | No |

### T-large architecture lane

Feature, Bug, Refactor, and MVP T-large share the same evidence chain, with
product / UX / `osp-decompose` replaced by the refactor target and tickets for
a refactor, and with the greenfield recon replacing the full scan for an MVP:

```text
intake -> problem definition / Bug framing / refactor framing -> scan
     -> baseline record (Bug mainline or refactor behavior) -> architecture or
     target design (change TRD + ADR + SAD view deltas) -> design review
     -> client decision -> decomposition (Feature/Bug/MVP) or tickets (Refactor)
     -> child or ticket delivery on the parent branch -> propagation
     -> post-propagation review -> integrated acceptance -> merge
     -> writeback -> close
```

- `osp-architecture-scan` writes per-K scan artifacts with `file:line` and a
  receipt; `osp-baseline` records and verifies the Bug mainline baseline.
- `osp-architecture-design` is the sole change-TRD/SAD writer; ADRs carry the
  mandatory plain-language summary.
- `osp-doc-review` checks the SAD against the latest accepted decision before
  the decision and after propagation.
- `osp-decompose` enforces T-small/T-medium children, `parent`,
  `covers`/`verify`, and one parent branch; `osp-build`/`osp-implement-spec`
  run in parent-branch mode. A refactor does not use `osp-decompose`; it uses
  one Refactor Spec with expand-contract tickets.
- `osp-propagate` updates the change TRD, SAD views/decision log, and docs
  index; `osp-integrated-acceptance` prepares the merge+accept ticket, and
  `osp-merge` merges.
- An MVP uses `osp-architecture-scan` mode `greenfield` instead of `full`, has
  no baseline record, and decomposes into one foundation child plus vertical
  slices; it produces the living PRD, the living SAD at `0.1.0`, a change TRD,
  and ADR(s) with the plain-language summary.

### TDD is the execution discipline for delivery/evidence types

| Type | RED | GREEN |
|---|---|---|
| Feature | The smallest failing test expressing the acceptance criterion | The same test passes; the full suite does not regress |
| Bug | A failing test that reproduces the defect | The same test passes; the regression test stays |
| Refactor | None; the behavior baseline is recorded first | The same baseline passes; the structure goal is met |
| MVP (children) | The child Feature's RED | The child Feature's GREEN; the foundation's smoke test is its own RED/GREEN |
| Experiment | A failing test for the evaluation tool/data pipeline (**instrument correctness**) | The instrument test passes; the hypothesis is judged by the verdict, not by GREEN |

Three hard rules:

1. **RED must precede implementation.** The failure output goes into the
   commit's `evidence` field; no RED evidence, no review.
2. **Experiment TDD targets the instrument, not the hypothesis.** An experiment
   that rejects the hypothesis is still a successful experiment; only an
   untrustworthy instrument (irreproducible results, wrong metrics) is a
   failure.
3. **Do not write a second TDD spec.** Every delivery task loads the existing
   `old-school-programming` skill; the workflow only requires it and checks its
   evidence. A Refactor uses the behavior baseline, not a new-behavior RED.

### Three gate groups

**Definition gates — get the work right**

- **intake gate:** type, family, size, decision class, touch budget, links,
  required capabilities. Within route-lead authority; no human needed.
- **framing gate:** the human confirms the problem, boundaries, and acceptance
  criteria; one-way-door items also settle the decision question. This is the
  mandatory framing conversation; skipping it is a violation.
- **readiness gate:** acceptance criteria are checkable, `blocked_by` is closed
  or a provisional decision is recorded, capabilities are present, and
  front-matter is valid.

**Execution gates — make the work safe**

- **commit gate:** the file-based request plus Git hooks, per commit.
- **host hook delivery:** Claude Code uses the plugin-native `hooks/hooks.json`;
  Trae, Codex, Gemini, Qwen, and Factory receive installer-written project
  configs. The installer records managed hooks in `.osp/install.json`, never
  double-writes a plugin-native host, and user-scope hooks run with
  `--user-scope` and are inert without `.osp/config.json`. SessionStart injects
  `OSP_ROOT` for `scripts/` and `templates/` resolution.
- **merge gate:** the router first-passes the branch diff (scope, evidence,
  conflicts, local checks) and hands the opinion to the human; the human
  approves, then the router merges. This is the second gate after the
  integration unit moves from commit to branch.

**Completion gates — prove the work**

- **acceptance gate:** reviewer evidence gate plus human value gate, per the
  matrix below.
- **writeback gate:** documents updated, docs index appended, worklog recorded,
  no stale references.
- **done gate:** kanban `done` only after all of the above; the board skill must
  be type-aware.

### Acceptance matrix

| Type | Agent-side evidence gate (reviewer) | Human acceptance gate | Done criterion |
|---|---|---|---|
| Feature | All Spec acceptance criteria green, tests pass, writeback complete; review is risk-based and mandatory for cross-module or public-interface changes; if skipped for a reversible change, the route lead signs the evidence gate | Does the result solve the stated need? | Both gates pass |
| Bug | RED reproduction + GREEN regression + root cause + no unrelated changes (T-large: mainline baseline green) | Is the observed behavior fixed? (T-small may be batch-confirmed) | Both gates pass |
| Refactor | Behavior baseline green before/after, public assertions unchanged, structure goal met, refactor lens, no behavior change | Does the structure meet the goal? | Both gates pass |
| Experiment | Instrument TDD evidence + pre-registration + reproducible result; a diagnostic finding is reviewer-signed | Does the verdict hold? (a validation Experiment; a diagnostic finding is confirmed at the parent's acceptance) | Both gates pass |
| Architecture | ADR written, invariants falsifiable, SAD views updated, downstream Specs updated or marked unaffected | The decision itself (human chooses) | ADR accepted + downstream closed |
| Algorithm | Problem formalized, human-defined metric, baseline, candidates, protocol, reproducible results | Protocol approved + verdict (human chooses) | Protocol and verdict recorded |
| MVP | Walking skeleton, every in-scope capability demoable through a real entry point, full suite, clean-environment quickstart, SAD/PRD consistency, no Blocker/High | Does the MVP solve the stated need, and does the demo work when the client runs it? | Both gates pass |

The core is the **two-gate model**: the reviewer owns evidence, the human owns
value; the route lead may sign neither. Feature-route exception: when review is
skipped for a reversible change, the route lead signs the evidence gate; one-way
doors and T-large never skip review
([ADR 2026-12-02 feature route](../adr/2026-12-02-feature-route-structure.md)).

### Two exceptions

1. **P0:** the route lead may open `doing` and dispatch immediately; framing is deferred
   but must be recorded before close; review and acceptance are not skipped. A
   P0 containment revert or fix-forward may merge without RED for the revert;
   re-landing the fix requires RED → GREEN.
2. **T-small:** framing may be batched; merge and accept may be combined into
   one checkpoint. A Feature T-small uses a small durable Spec in `docs/specs/`;
   `.osp/plan.md` mirrors it. A Bug T-small may use `.osp/plan.md` as its
   primary document. An Experiment T-small may use a compressed protocol and
   batch framing with protocol, but it still commits the pre-registration before
   the run. Compress the ceremony, not the gates.

### Human touch budget

| Type | Framing | Decision | Merge | Acceptance | Total |
|---|---|---|---|---|---|
| Feature | 1–3 / 1–5 / 1–10 (by tier) | 0–2 | 1 | 1 | T-small 3–5; T-medium 3–9; T-large 3–14 |
| Bug (T-small/T-medium) | 1 (batchable) | 0 | 1 (batchable) | 1 (T-small batch) | 2–3 |
| Bug (T-large) | 1 | 1 | 1 (+ P0 containment) | 1 | 3–4 |
| Refactor (T-small / T-medium / T-large) | 0 / 1 / 1 | 0 / 0 / 0–1 | 1 / 1 / 1 | 0 | 1 / 2 / 2–3 |
| Experiment | 1 | 1 (protocol) | 0 | 1 (verdict) | 3 |
| Architecture | 1 | 1 (decision is acceptance) | 0 | 0 | 2 |
| Algorithm | 1 | 1 (protocol) | 0 | 1 (verdict) | 3 |
| MVP | 1 (grill ≤6 rounds) | 2 (scope + architecture) | 0 (folded) | 1 (with merge) | 4 |

Over budget triggers a retrospective, not silent overtime. This table is also
the basis for the attention slot limit. An Experiment's 3 touches apply to a
standalone/own-verdict experiment; T-small may batch framing and protocol into
2. A child Experiment is covered by the parent's gates and adds 0 unless it
changes the parent's metric, decision rule, budget, or scope (then +1 protocol
touch). A Bug diagnostic child is capped at T-medium.

Feature framing is tiered: T-small 1–3, T-medium 1–5, T-large 1–10 rounds. The
caps are ceilings, not targets; the grill stops on the done checklist. One
framing round is one touch. MVP framing is one ticket containing up to six
grill rounds; the rounds are dialogue inside that ticket, not separate gates.
Refactor merge and acceptance share one ticket.
Experiment re-grades at intake, after protocol,
after instrument GREEN, and at child decomposition.

### Kanban state machine

Coarse status lives in `.osp/kanban.md`; the fine-grained stage lives in the
primary-document front-matter or `.osp/plan.md`:

```text
backlog ──> doing ⇄ blocked
              │  ⇅
           parked
              │
            done
```

- `parked` exists for attention overflow parking; `blocked` must record a wake
  condition.
- `backlog → done` is not allowed.
- `doing` means any active stage; the exact stage is in the front-matter
  `stage`.
- A parent row cannot move to `done` while any child row is not `done`; the
  done gate is type-aware, not a checkbox count.

## 6.2 Attention runtime

The attention protocol answers four questions: what deserves to become a ticket,
who may interrupt, how slots are scheduled, and what happens when the human does
not answer.

### Three principles

1. **One route lead, multiple channels:** the route lead is the account owner,
   default entry, and scheduler, not a switchboard. A delivery item has a
   router (AM in `direct`, PM in `relay`) and a worker lead (PM); a decision
   item has its decision lead. Specialists do not open a delivery client
   channel; the PM presents their rounds.
2. **Direct dialogue, centralized state:** the decision lead talks to the human
   directly; in a delivery item the PM is the single user interface and relays
   specialist rounds verbatim; when done, each role hands only the structured
   conclusion to the route lead for recording.
3. **The route lead owns "when", specialists own "what", the human owns "what
   is decided".**

### Lead roles and worktrees

- The router (`am` in `direct` delivery; `pm` in `relay`) runs triage, the
  board/plan/state, attention scheduling, branch creation, the PM handoff, the
  merge first pass, the merge, and close. The worker lead (PM) owns the item's
  content and the commit batch. The decision lead owns its architecture or
  algorithm route end to end.
- A delivery item has **one branch and one worktree**, created by the router
  (`direct`) or the PM (`relay`). Placement follows the `orca worktree create`
  receipt, and a missing worktree or branch is created only with the user's
  consent (the placement self-check). All delivery workers use that worktree
  serially; per-role session child branches are retired. Relay defaults to no
  separate worktree: sub-agents run serially in the item working tree.
- A decision item has no work-item branch, worktree, or merge; it commits its
  documents on the current working branch.

### Tickets: the only thing that may consume attention

`.osp/inbox.jsonl` is an append-only event log; one writer per ticket id: the
requester writes its own events, and the route lead writes scheduling events
and its own tickets.

| Field | Meaning |
|---|---|
| `id` / `item` | `D<n>` / `K<n>` |
| `type` | product / architecture / algorithm / acceptance / merge / risk / scope / framing |
| `human_required` | When true, the only default action is `block`; no auto-execution |
| `reversibility` | two-way / one-way |
| `question` | One sentence |
| `options` | Each with label / summary / consequence |
| `questions` | For a framing ticket: up to four objects with `id` / `question` / `options` / `recommendation` / `blocking` |
| `recommendation` / `why` | Recommendation and rationale, at most two lines |
| `evidence` | Links to documents, commits, test output |
| `blast_radius` | What is affected if the call is wrong |
| `deadline` / `default_action` | Deadline; what happens on silence |
| `requester` / `channel` | Who opened it; where the conversation happens |
| `presented_by` | Who presented the question: the PM for a delivery item, the decision lead for a decision item, or the route lead in a fallback |
| `proxy` | True when the route lead presents another role's question |
| `status` | open / answered / expired / withdrawn / superseded |

Lifecycle:

```text
opened ──> answered
   ├────> expired      only for human_required=false two-way tickets
   ├────> withdrawn    question no longer relevant
   └────> superseded   replaced by a newer ticket
```

Tickets are append-only, never deleted; current state is the last event for the
same `id`.

A **framing ticket** carries up to four question objects in `questions`. One
grill round is one framing ticket and one touch; the next round supersedes the
previous, so at most one framing ticket is open at a time.

A **decision ticket** on the Architecture or Algorithm routes (`architecture`,
`algorithm`, `acceptance` on a decision work item) carries an `evidence`
reference to the plain-language decision brief in the primary document
(ADR / Algorithm Note). The brief is written **before** the ticket opens and is
gate-enforced; the brief text never lives in the ticket event
([ADR 2026-12-03 decision support](../adr/2026-12-03-decision-support-and-teaching-layer.md)).

### Mandatory vs consultation tickets

- **Mandatory** (`human_required=true`): three-domain decisions, framing, merge,
  acceptance, risk, scope. Default action `block`.
- **Consultation** (`human_required=false`): a reversible choice the agent is
  confident about but wants a second opinion on. Default
  `proceed_with_recommendation`, auto-executed and recorded after 24 hours.
- A reversible execution choice the agent is fully confident about **does not
  become a ticket**; the decision is recorded directly in the worklog. Filing
  tickets is not diligence; it is attention cost.

### Who may interrupt

| Trigger | Situation | Mode |
|---|---|---|
| Router | Red mainline, data-loss risk, gate offline, security, blocked item | Immediate interruption |
| Router | Branch merge decision | Immediate or checkpoint |
| PM worker lead | Delivery requirement deepening, scope, review outcome | Scheduled conversation |
| Decision lead | Architecture/algorithm decision, protocol approval | Scheduled; immediate when blocked |
| Anyone | Consultation ticket | Queue, 24-hour default |

Only three kinds of immediate interruption exist: P0, a one-way door with work
stopped, and merge decisions. Everything else goes to a checkpoint.

### Slot algorithm

- Slot limit **3**, configurable 2–5; counted per human, not per agent.
- **Attention unit** = a work item in `framing / awaiting_decision /
  awaiting_merge / awaiting_acceptance`. Batched T-small items share one slot.
  Agent-only execution stages do not hold a slot.
- When slots are full, the new unit enters the `ready_for_attention` queue,
  ordered by `human_required` > deadline > age > value.
- When the acceptance queue exceeds **6**, the route lead must stop dispatching new work
  and clear the queue first.
- One work item may have at most **3 open tickets**; beyond that, consolidate
  the questions.
- If the human is unresponsive for **48 hours**: two-way items move to `parked`;
  one-way items stay `blocked`; the route lead must not infer consent.

A slot is released in only four ways: answered, accepted, parked, closed.

### Global attention ledger

The slot limit is per **human** and shared across projects. It lives in
`~/.osp/attention.jsonl`:

```json
{"ts":"...","event":"reserve|release|expire","slot_id":"...","project_id":"...","item":"K37","ticket":"D12","expires_at":"...","reason":"..."}
```

- Only scheduling metadata, never project content; project data stays in each
  `.osp/`.
- Writes use `~/.osp/attention.lock`; reads merge each project's inbox.
- Ticket ids are project-local sequence numbers; cross-project digests must
  render `project_id` (e.g., `proj-a/D12`) so two projects cannot both show `D12`.
- If unwritable, fall back to a project-local `.osp/attention.jsonl` and warn; do
  not block work.

### Checkpoints and digests

Checkpoint triggers: the human initiates, a fixed cadence (default twice a day),
a slot frees, the queue reaches 6, or a one-way door with work stopped.

The route lead's digest:

```text
Checkpoint 17:30 · 3 slots full · 2 items queued
1. K37 requirement framing (D12) — recommend narrowing scope to X; about 5 minutes
2. K38 architecture one-way door (D13) — recommend option B; irreversible; due today 20:00
3. K39 Bug acceptance (D14) — evidence green; recommend accept
Reply: D12 agree, D13 choose B, D14 accept
```

Show at most 5 items per checkpoint; the rest appear as "N more not shown".
Batch answers and "all recommendations except D13" are supported.

### Semantics of silence

| Ticket | Result of silence |
|---|---|
| Two-way consultation | Executes the recommendation at the deadline; records the assumption |
| One-way mandatory | Blocks indefinitely; never auto-executes |
| Acceptance | Blocks indefinitely; never auto-accepts |
| Merge | Blocks indefinitely; never auto-merges |

In one sentence: **reversible work proceeds on silence; irreversible work blocks
on silence.**

### Attention metrics

Use one unit only: a **touch**—one human message that resolves one or more
tickets. Do not count minutes.

Each work item records `budget` and `used`; over budget triggers a
retrospective. The route lead reports periodically: touch usage per item, decision
latency, queue depth and oldest ticket age, immediate interruptions per day,
acceptance queue depth, and the rate at which the human overrides
recommendations.

## 6.3 Execution runtime and Orca mapping

### Three layers to Orca

| OSP concept | Orca primitive | Note |
|---|---|---|
| Router / worker lead | Resident bot chat + `orca orchestration` | No code; schedules, records, and (PM) owns the item |
| Specialist role | Resident bot chat, summonable | Delivery questions go through the PM; a decision lead talks to the human directly |
| Execution role | Worker (`worker-start`) | No human contact |
| Work item | One or more Runs | A Run is an execution episode, not the truth |
| Task | Orca Task + dispatch | `task-create` + `worker-start` |
| Decision gate | `ask` / `reply` (immediate only) + inbox | Tickets are the truth |
| Merge gate | Local branch + router first pass + human approval + router merge | The second gate, independent of the commit gate |

Roles are decoupled from agents: `roles/<id>/` defines persona and
responsibility; the Orca agent id is only an execution engine. A role can switch
agents while its worklog stays attributed to the same `role_id`.

### Role packages and task briefs

Before dispatch, the dispatching lead (router for the PM handoff, PM for a
specialist) reads files and assembles three things:

1. **Role package:** `roles/<id>/SOUL.md` + `role.toml` + `SKILL.md`, embedded
   SOUL-first, plus the role's worklog — the default last five records, or the
   lead-selected records from `.osp/context/manifests/<id>.json` (rendered with
   evidence and capped `files` path lists).
2. **Work-item context:** primary document path, related ADR/SAD view/Algorithm
   Note, and the `.osp/context/` digest.
3. **Task brief:** target, change, constraints, editable scope, done evidence,
   context references, execution machine.

The brief must be self-contained: the worker does not need to read the whole
repository and does not need to ask the human. If information is missing, it may
only `ask` the dispatching lead; it must not guess.

### Dispatch sequence

```text
Delivery:
Human → Router        propose a delivery requirement
Router                intake triage → work item K<n> → one branch/worktree
Router → PM bot       direct-mode handoff (the only router handoff)
PM                    framing conversation → requirement commit
PM → Specialist bots  design → engineer (TDD) → reviewer (pre-commit)
PM                    review loop → post-review commit batch
PM → Router           done signal (branch head, commits, verdict)
Router                first pass → merge ticket → merge → close

Decision:
Human → Architect / Algo-designer  user-initiated decision route
Decision lead                       intake → framing → design → review
Decision lead → Human               decision ticket + brief
Decision lead                       propagate → close (no merge)
```

### Parallelism rules

- Across work items: limited by attention slots, not by agent count.
- Within a delivery item: serial by default in the item's one worktree; a PM
  dispatch is one stage at a time. Parallel writers are a signal to decompose.
- Write conflicts: one writer per worktree; the worker lead serializes stages.
- Merge queue: the router is the only merger; one merge at a time per
  integration branch. After any merge, other branches refresh onto the new head
  and re-run the first pass.
- Batch merge: a T-small Bug batch merges one branch at a time; same-file Bugs
  do not share a checkpoint.
- The document line and the coding line may run in parallel; within the coding
  line, the same module still has a single writer.

### Triggers, threads, and channels

External adapters call `scripts/osp_trigger.py ingest`; records land in
`.osp/triggers.jsonl`. The fast path checks source, duplicate external id, item
state, and human-required, then routes `worker | am | ticket | drop`. The
route lead's slow path drains `am/ticket` at SessionStart, dispatch, and
checkpoints.

A **thread** is the event stream for one work item or one external thread (PR,
IM topic, CI run); a worker is subscribed to its work item's thread through the
bounded brief. Channels are adapters (Trae chat, IM, GitHub, CI, scheduler); the
route lead routes external events and intake. A delivery item speaks to the
client through its PM; a decision item through its decision lead. A new
instruction while a worker runs is queued, not blocking; a scope change is
re-triaged as a ticket.

### Event-to-file protocol

The core discipline of Option C: **Orca events are triggers; files are the
truth.**

| Orca event | Write-back location | Writer |
|---|---|---|
| `worker-start` | Work item `session_refs` + worklog | route lead |
| `worker_done` | Worklog (summary/files/commit/evidence) + Spec checkboxes | route lead |
| `ask` | Within authority → the lead answers and records; otherwise → inbox ticket | route lead |
| `escalation` | Work item `blocked` + incident ticket | route lead |
| merge | Worklog + merge record | router |
| Document change | `.osp/docs/index.jsonl` event | route lead |

Non-P0 events are written within one checkpoint; P0 immediately. If the route
lead crashes, the next lead rebuilds state from files; Orca history is
reference only.

### Escalation and anomalies

- Worker `ask` → the route lead first checks its authority boundary; if outside,
  route to the relevant specialist or open a ticket; **never answer on the
  specialist's behalf**.
- Worker stops without `worker_done` → use `worker-show` to distinguish `lost`
  from `exited`; silence and time are not proof of exit, and must not trigger
  automatic retries of irreversible operations.
- Two workers conflict → the worker lead serializes them; no two writers on the
  same file.
- Gate offline → treat as P0; no merges until restored.
- Route-lead session dies → the new lead recovers from inbox + state + kanban;
  no state loss.

### Merge gate

1. The worker lead signals done and the branch passed the commit gate; the
   requirement commit and the post-review batch are on the item branch.
2. The router does a first pass on `git diff <main>...<branch>`: scope, files,
   evidence, conflicts, and local checks. The first pass only decides "is this
   ready for the human"; it is not a deep code review.
3. The router opens a merge ticket and hands the first-pass opinion to the
   human.
4. After human approval, the router merges the branch into the main branch
   (no-ff by default; conflicts resolved before the ticket).
5. The router records the merge commit, worklog, docs index, and closes the
   task.

The merge ticket is mandatory; silence blocks; never auto-merge. PR-hosted merge
is out of scope for this project.

### Single-host degradation without Orca

| Capability | Orca mode | Single-host mode |
|---|---|---|
| Execution | Worker + worktree | Sequential sub-agents or the same agent |
| Parallelism | Multiple worktrees | Serial or limited parallelism |
| Merge gate | Local branch + router first pass + human approval | Local branch + PM first pass + human approval (sequential) |
| Counsel channel | Separate bot chat | Role hat / skill |
| Attention protocol | Inbox | **Exactly the same** |
| Truth source | Files | **Files** |

Degradation changes only the execution transport, not the protocol. This is
where the "zero-dependency, works out of the box" constraint lands.

### Prohibitions

- **Router:** no source edits; no specialist routing, framing, or content
  decisions; no approving one-way doors, acceptance, or scope; no bypassing
  commit/merge gates; no treating Orca state as truth.
- **Worker lead (PM):** no self-review; no commit before the review verdict; no
  accepting its own work; relay only under the documented process duties.
- **Worker:** no direct client contact in a delivery item; no commit; no
  `--no-verify`; no files outside the brief; no self-acceptance; no merging.
- **Decision lead:** presents its own decisions and commits its documents; no
  code merge and no self-acceptance beyond the client decision gate.
- **Reviewer:** no merging; no editing the code under review; no self-review
  using the author's context.

## 6.4 Failure handling and watchdog runtime

### Failure classes and first response

| Class | Failure | First response | Owner |
|---|---|---|---|
| Attention | Human silence past deadline | Two-way items execute the default; one-way items stay blocked | route lead |
| Attention | Ambiguous answer | Open a clarification ticket; do not guess | route lead / requester |
| Attention | Slot overflow | Park the lowest-priority item with a wake condition | route lead |
| Attention | Attention queue > 6 | Stop dispatching; clear the queue | route lead |
| Execution | Worker stalled | `worker-show` → `send` a nudge → stop or retry | route lead |
| Execution | Worker lost / exited | Distinguish first; silence is not proof of exit | route lead |
| Execution | Out-of-scope changes | Commit gate rejects; reviewer blocks; router rejects the branch | Gate / reviewer / router |
| Execution | Self-acceptance or gate bypass | Hard block; open a risk ticket; human decides | route lead |
| Execution | Role overreach | Refuse dispatch or commit; retrospective | route lead |
| State | Docs index drift | Rebuild the index | route lead |
| State | Kanban/primary-document mismatch | The document wins; update the kanban | route lead |
| State | Missing front-matter | Mark legacy or backfill | Producing specialist |
| State | Orphan work item | Park or close with a reason | route lead |
| State | Circular `blocked_by` | Reject the link; human adjudicates | route lead |
| Infrastructure | Orca unavailable | Degrade to single-host; record; reconcile on return | route lead |
| Infrastructure | Route-lead crash | New lead recovers from files | New lead |
| Infrastructure | Gate offline | P0; no merges until restored | route lead |
| Infrastructure | Global ledger unwritable | Project-local ledger + warning | route lead |
| Infrastructure | Hook failure | Read `.osp/hook-errors.log`; repair | route lead |

### Watchdog: duties, checks, cadence

The watchdog is **not a new role and not a background daemon**; it is a duty of
the route lead. It runs:

- before every dispatch (light check);
- at every checkpoint (full check);
- on optional Orca automation ticks (30–60 minutes);
- on SessionStart and human interaction in single-host mode.

Full checklist:

1. **Gate health:** `.git/hooks` installed and executable; no new errors in
   `.osp/hook-errors.log`.
2. **Mainline health:** CI / build status; a red mainline is P0 immediately.
3. **Gate bypass audit:** compare `git log` with `.osp/commit-history/`; any
   unmatched commit is P0.
4. **Worker health:** running, stalled, lost; tasks with no progress for too
   long.
5. **Work-item health:** `doing` with no worklog for N days; orphan items;
   circular dependencies.
6. **Attention health:** expired tickets, queue depth, slot consistency with the
   global ledger, acceptance queue.
7. **State health:** docs index staleness; documents missing front-matter;
   kanban/primary-document status conflicts.

Output goes into the `health` block of `.osp/state.md`; no separate report file.
Deterministic repairs (rebuild the index, release orphan slots) are done and
recorded; non-deterministic repairs (overreach, gate bypass) must open a ticket.

### Key failure sequences

**Route-lead crash / restart**

1. Read `state.md`, `kanban.md`, `inbox.jsonl`, recent worklogs, and the global
   attention ledger.
2. Rebuild slots: count items in human-facing stages, reconcile with the ledger,
   release orphan reservations.
3. Verify gates and any Orca workers still running.
4. Present a "resumed" digest: what is in flight, what is stuck, what the human
   must do.
5. Depend on no old chat history.

**Orca unavailable**

1. Mark `L0` in `state.md`.
2. Stop new dispatches; move in-flight tasks to sequential execution.
3. Record the degradation in the worklog.
4. When Orca returns: list runs/workers, adopt or close orphans, correct
   `session_refs`, switch back to `L1`.

**Gate offline**

1. Open a P0 ticket.
2. Stop merges; branch work may continue but is marked "not gated".
3. After restoration, re-run evidence checks on every commit made while offline,
   then allow merges.

**Gate bypass**

1. Freeze the branch and open P0.
2. Compare commits with requests; re-run evidence checks.
3. Even if evidence is valid, record an exception; the human decides whether to
   accept it.
4. Do not rewrite Git history unilaterally.
5. A repeat becomes a process change, not another patch.

**Worker stall**

1. `worker-show` / `worker-read`.
2. `send` a specific question, not "are you okay".
3. Two checkpoints with no progress → stop and retry with a narrower brief, or
   split the task.
4. Two consecutive stalls on the same task → hand to the human; usually the
   brief is ambiguous.

**State drift**

1. Rebuild the docs index.
2. Correct the kanban from the documents.
3. Re-derive slots from work items; release orphans.
4. Record the repair in `state.md`; never silently.

### Circuit breakers

States: `normal → degraded (stop new dispatch, finish in-flight) → frozen (only
P0 and human-initiated work)`.

Triggers:

- 2 gate bypasses in 7 days → freeze merges;
- 3 worker stalls on the same task → stop retrying; hand to the human;
- 2 acceptance rejections on the same item → return to framing, not execute;
- queue > 6 or a one-way ticket blocked for more than 48 hours → stop
  dispatching;
- gate offline for more than one checkpoint → freeze.

Leaving a circuit breaker requires a human ticket; the route lead cannot
self-recover from `frozen`.

### Failure ownership and learning

Each failure has exactly one owner: the router and PM own state and scheduling,
specialists own documents and decision quality, workers own code, reviewers own
evidence, the human owns irreversible decisions and acceptance.

The same class of failure twice must go to a retrospective, whose only outputs
are:

- change a template (Spec / ADR / change TRD / brief);
- change a skill (role SKILL or process skill);
- change a gate (hook / validation rule);
- change a role boundary (responsibility or layer).

Do not blame agents; fix the process artifact that produced the failure.
