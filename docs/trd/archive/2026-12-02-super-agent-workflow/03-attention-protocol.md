---
id: trd-super-agent-workflow-03-attention-protocol
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 03 Attention Protocol

> Up: [index.md](index.md) · Previous: [02 Lifecycle and Stage Gates](02-lifecycle-and-gates.md) · Next: [04 Execution Protocol and Orca Mapping](04-execution-and-orca.md)

The attention protocol answers four questions: what deserves to become a ticket, who may interrupt, how slots are scheduled, and what happens when the human does not answer.

## Three Principles

1. **One account, multiple channels**: the AM is the account owner, default entry, and scheduler, not a switchboard. Specialists may talk to the human directly in their own channel.
2. **Direct dialogue, centralized state**: specialists talk directly to avoid information loss through AM relay; when done, they hand only the structured conclusion to the AM for recording.
3. **The AM owns "when", specialists own "what", the human owns "what is decided".**

## Tickets: The Only Thing That May Consume Attention

`.osp/inbox.jsonl` is an append-only event log; the AM is the sole writer.

| Field | Meaning |
|---|---|
| `id` / `item` | `D<n>` / `K<n>` |
| `type` | product / architecture / algorithm / acceptance / merge / risk / scope / framing |
| `human_required` | when true, the only default action is `block`; no auto-execution |
| `reversibility` | two-way / one-way |
| `question` | one sentence |
| `options` | each with label / summary / consequence |
| `questions` | for a framing ticket: up to four objects with `id` / `question` / `options` / `recommendation` / `blocking` |
| `recommendation` / `why` | recommendation and rationale, at most two lines |
| `evidence` | links to documents, commits, test output |
| `blast_radius` | what is affected if the call is wrong |
| `deadline` / `default_action` | deadline; what happens on silence |
| `requester` / `channel` | who opened it; where the conversation happens |
| `status` | open / answered / expired / withdrawn / superseded |

Lifecycle:

```
opened ──> answered
   ├────> expired      only for human_required=false two-way tickets
   ├────> withdrawn    question no longer relevant
   └────> superseded   replaced by a newer ticket
```

Tickets are append-only, never deleted; current state = the last event for the same `id`.

A **framing ticket** carries up to four question objects in `questions`. One
grill round is one framing ticket and one touch; the next round supersedes the
previous, so at most one framing ticket is open at a time.

A **decision ticket** on the Architecture or Algorithm routes (`architecture`,
`algorithm`, `acceptance` on a decision work item) carries an `evidence`
reference to the plain-language decision brief in the primary document
(ADR / Algorithm Note). The brief is written **before** the ticket opens and
is gate-enforced; the brief text never lives in the ticket event
([ADR: decision-support and teaching layer](../../../adr/2026-12-03-decision-support-and-teaching-layer.md)).

### Mandatory vs Consultation Tickets

- **Mandatory** (`human_required=true`): three-domain decisions, framing, merge, acceptance, risk, scope. Default action `block`.
- **Consultation** (`human_required=false`): a reversible choice the agent is confident about but wants a second opinion on. Default `proceed_with_recommendation`, auto-executed and recorded after 24 hours.
- A reversible execution choice the agent is fully confident about **does not become a ticket**; the decision is recorded directly in the worklog. Filing tickets is not diligence; it is attention cost.

## Who May Interrupt

| Trigger | Situation | Mode |
|---|---|---|
| AM | Red mainline, data-loss risk, gate offline, security | Immediate interruption |
| AM | Branch merge decision | Immediate or checkpoint |
| r-analyst | Requirement deepening (grilling) | Scheduled conversation |
| architect | Architecture decision | Scheduled; immediate when blocked |
| algo-designer | Algorithm decision, protocol approval | Scheduled; immediate when blocked |
| Anyone | Consultation ticket | Queue, 24-hour default |

Only three kinds of immediate interruption: P0, one-way door with work stopped, and merge decisions. Everything else goes to a checkpoint.

## Slot Algorithm

- Slot limit **3**, configurable 2–5; counted per human, not per agent.
- **Attention unit** = a work item in `framing / awaiting_decision / awaiting_merge / awaiting_acceptance`. Batched T-small items share one slot. Agent-only execution stages do not hold a slot.
- When slots are full, the new unit enters the `ready_for_attention` queue, ordered by `human_required` > deadline > age > value.
- When the acceptance queue exceeds **6**, the AM must stop dispatching new work and clear the queue first.
- One work item may have at most **3 open tickets**; beyond that, consolidate the questions.
- If the human is unresponsive for **48 hours**: two-way items move to `parked`; one-way items stay `blocked`; the AM must not infer consent.

A slot is released in only four ways: answered, accepted, parked, closed.

### Global Attention Ledger

The slot limit is per **human** and shared across projects. It lives in `~/.osp/attention.jsonl`:

```json
{"ts":"...","event":"reserve|release|expire","slot_id":"...","project_id":"...","item":"K37","ticket":"D12","expires_at":"...","reason":"..."}
```

- Only scheduling metadata, never project content; project data stays in each `.osp/`.
- Writes use `~/.osp/attention.lock`; reads merge each project's inbox.
- Ticket ids are project-local sequence numbers; cross-project digests must render `project_id` (e.g., `proj-a/D12`) so two projects cannot both show `D12`.
- If unwritable, fall back to a project-local `.osp/attention.jsonl` and warn; do not block work.

## Checkpoints and Digests

Checkpoint triggers: the human initiates, a fixed cadence (default twice a day), a slot frees, the queue reaches 6, or a one-way door with work stopped.

The AM's digest:

```
Checkpoint 17:30 · 3 slots full · 2 items queued
1. K37 requirement framing (D12) — recommend narrowing scope to X; about 5 minutes
2. K38 architecture one-way door (D13) — recommend option B; irreversible; due today 20:00
3. K39 Bug acceptance (D14) — evidence green; recommend accept
Reply: D12 agree, D13 choose B, D14 accept
```

Show at most 5 items per checkpoint; the rest appear as "N more not shown". Batch answers and "all recommendations except D13" are supported.

## Semantics of Silence

| Ticket | Result of silence |
|---|---|
| Two-way consultation | Executes the recommendation at the deadline; records the assumption |
| One-way mandatory | Blocks indefinitely; never auto-executes |
| Acceptance | Blocks indefinitely; never auto-accepts |
| Merge | Blocks indefinitely; never auto-merges |

In one sentence: **reversible work proceeds on silence; irreversible work blocks on silence.**

## Attention Metrics

Use one unit only: a **touch**—one human message that resolves one or more tickets. Do not count minutes.

Each work item records `budget` and `used`; over budget triggers a retrospective. The AM reports periodically:

- touch usage per item (`used / budget`);
- decision latency (ticket opened to answered);
- queue depth and oldest ticket age;
- immediate interruptions per day by type;
- acceptance queue depth;
- the rate at which the human overrides recommendations.

## Failure Handling

Ticket-related failure handling (silence, ambiguity, expiry, slot overflow) is in [06 Failure Handling and Watchdog](06-failure-handling-and-watchdog.md).
