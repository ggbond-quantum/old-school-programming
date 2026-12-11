---
name: osp-attention
description: 'The attention protocol: create decision tickets, apply mandatory vs consultation rules, schedule the three attention slots, present checkpoint digests, and enforce the silence defaults. Use when a route lead opens, answers, expires, or presents attention tickets.'
---

# OSP Attention

Human attention is the scarce resource. This skill owns the only queue allowed
to consume it.

## Files

- `.osp/inbox.jsonl` — append-only ticket events; **one writer per ticket id**:
  the requester writes `opened` / `answered` / `superseded`; the route lead
  writes `reserved` / `released` / `expired` scheduling events and its own
  tickets.
- `.osp/triggers.jsonl` — external event intake; `route=ticket` triggers become
  inbox tickets when the route lead drains them.
- `~/.osp/attention.jsonl` — cross-project slot ledger (metadata only).
- `.osp/state.md` — `Enforcement` and `Health` rows.
- `.osp/plan.md` — the active session checklist.

## Ticket schema

| Field | Meaning |
|---|---|
| `id` / `item` | `D<n>` / `K<n>` |
| `type` | product / architecture / algorithm / acceptance / merge / risk / scope / framing |
| `human_required` | true → default action must be `block` |
| `reversibility` | two-way / one-way |
| `question` | one sentence |
| `options` | label / summary / consequence |
| `questions` | for a framing ticket: up to four objects with `id` / `question` / `options` / `recommendation` / `blocking` |
| `recommendation` / `why` | recommendation and rationale, at most two lines |
| `evidence` | docs, commits, test output |
| `blast_radius` | what is affected if the call is wrong |
| `deadline` / `default_action` | deadline; what happens on silence |
| `requester` / `channel` | who opened it; where the conversation happens |
| `presented_by` | who presented the question: the PM for a delivery item, the decision lead for a decision item, or the route lead in a fallback |
| `proxy` | true when the presenter is not the question owner |
| `status` | open / answered / expired / withdrawn / superseded |

Lifecycle: `opened → answered | expired | withdrawn | superseded`. Tickets are
append-only; current state is the last event for the same `id`.

A **framing ticket** carries up to four question objects in `questions`. One
grill round is one framing ticket and one touch; the next round supersedes the
previous, so at most one framing ticket is open at a time.

## Mandatory vs consultation

- **Mandatory** (`human_required=true`): three-domain decisions, framing, merge,
  acceptance, risk, scope. Default `block`.
- **Consultation** (`human_required=false`): a reversible choice the agent is
  confident about but wants a second opinion on. Default
  `proceed_with_recommendation` after 24 hours.
- A reversible choice the agent is fully confident about does **not** become a
  ticket; record it in the worklog.
- External triggers never open tickets directly. The route lead drains
  `route=am|ticket` from `.osp/triggers.jsonl` and opens the ticket itself.

## Presentation

- `client_interaction` from `.osp/plan.md` decides the channel; default
  `direct`.
- **Delivery** (`feature`, `bug`, `refactor`, `experiment`, `mvp`): the PM
  worker lead is the single presenter, in both modes. It presents its own
  round directly (`proxy: false`) and a specialist's prepared round verbatim
  (`presented_by: pm`, `proxy: true`); the specialist records the answer and
  writes `answered`.
- **Decision** (`architecture`, `algorithm`): the decision lead presents in
  its own channel (`proxy: false`) in both modes; no router or PM relays.
- **Router-level tickets** (branch/workspace, merge, blocked item): the AM
  presents in `direct`; the relay PM presents because it is also the router.
- A proxy presentation records `presented_by: <lead id>` and `proxy: true`;
  never silent, never rewritten.

## Slots

- Limit **3**, configurable 2–5; counted per human, not per agent.
- An attention unit is a work item in `framing`, `awaiting_decision`,
  `awaiting_merge`, or `awaiting_acceptance`. Batched T-small items share one
  slot. Agent-only execution does not hold a slot.
- When slots are full, the item enters `ready_for_attention`, ordered by
  `human_required` > deadline > age > value.
- When the acceptance queue exceeds **6**, stop dispatching new work.
- One item may have at most **3 open tickets**; consolidate beyond that.
- Unresponsive for **48 hours**: two-way items move to `parked`; one-way items
  stay `blocked`; never infer consent.

## Global ledger

The limit is shared across projects through `~/.osp/attention.jsonl`; only
scheduling metadata is stored:

```
python scripts/osp_attention.py reserve --project <id> --item K<n> --ticket D<n>
python scripts/osp_attention.py release --slot s1 --reason "..."
python scripts/osp_attention.py expire
python scripts/osp_attention.py status
python scripts/osp_attention.py rebuild --scan <project-root> --scan <project-root>
python scripts/osp_attention.py digest --scan <project-root> --scan <project-root>
```

- `reserve` refuses at 3 active slots; the item is queued/parked, never
  overbooked. It is idempotent for the same project + item + ticket.
- `release` is idempotent; release when the ticket is answered, accepted, parked,
  or the item closes.
- `expire` frees reservations past their `expires_at` (default 48h).
- `rebuild` folds the ledger events; with `--scan` it reconstructs one unit per
  project + item from open inbox tickets and reports overflow as queued.
- `digest` renders `project_id/D<n>` (for example `proj-a/D12`), at most five
  items; ticket ids stay project-local.
- If the home ledger is unwritable, the script falls back to
  `.osp/attention.jsonl` with a warning and work continues.
- Never put project prompts or content in the ledger; ids only.

## Health and circuit

`/osp-watchdog` checks the attention queue, the ledger, and the rest of the
state. `degraded` (queue > 6, index drift, ledger fallback) means finish in
flight and start no new dispatch; `frozen` (gate offline, one-way ticket > 48h,
two bypass suspects) means stop and open a P0 ticket. Deterministic repairs are
recorded; the rest go to the human.

## Who may interrupt

| Trigger | Situation | Mode |
|---|---|---|
| Router | Red mainline, data-loss risk, gate offline, security, blocked item | Immediate |
| Router | Branch merge decision | Immediate or checkpoint |
| Worker lead (PM) | Delivery requirement, scope, review outcome | Scheduled |
| Decision lead | Architecture/algorithm decision, protocol approval | Scheduled; immediate when blocked |
| Anyone | Consultation ticket | Queue, 24-hour default |

Delivery product questions are always presented by the PM; a decision item's
questions by its decision lead; router-level questions by the AM (PM in relay).

## Checkpoint digest

```
Checkpoint 17:30 · 3 slots full · 2 items queued
1. K37 requirement framing (D12) — recommend narrowing scope to X; about 5 minutes
2. K38 architecture one-way door (D13) — recommend option B; irreversible; due today 20:00
3. K39 Bug acceptance (D14) — evidence green; recommend accept
Reply: D12 agree, D13 choose B, D14 accept
```

Show at most 5 items; the rest are "N more not shown". Batch answers and
"all recommendations except D13" are supported.

## Silence

| Ticket | Silence result |
|---|---|
| Two-way consultation | Execute the recommendation at the deadline; record the assumption |
| One-way mandatory | Blocks indefinitely; never auto-executes |
| Acceptance | Blocks indefinitely; never auto-accepts |
| Merge | Blocks indefinitely; never auto-merges |

**Reversible work proceeds on silence; irreversible work blocks on silence.**

## Failure handling

- Ambiguous answer → open a clarification ticket; do not guess.
- Stale ticket → `withdrawn` with a reason; release the slot if no other open
  ticket remains.
- Specialist floods → throttle and consolidate.
- Route-lead restart → rebuild slots from the board, inbox, and worklogs; no
  chat history is required.

## Checklist

- [ ] Every ticket has a reversibility and a default action.
- [ ] Mandatory tickets never auto-execute.
- [ ] The slot count matches the global ledger.
- [ ] Every ticket records `presented_by` and `proxy`.
- [ ] The checkpoint digest is at most 5 items and supports batch answers.
