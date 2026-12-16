---
name: osp-attention
description: '[Process & team] The attention protocol: create decision tickets, apply mandatory vs consultation rules, schedule the three attention slots, present checkpoint digests, and enforce the silence defaults. Use when a route lead opens, answers, expires, or presents attention tickets.'
---

# OSP Attention

The attention protocol: create decision tickets, apply mandatory vs consultation rules, schedule the three attention slots, present checkpoint digests, and enforce the silence defaults.

## Trigger

- Open, answer, expire, withdraw, or supersede an attention ticket.
- Present a checkpoint digest, or apply a ticket's deadline and default action.
- Not for board-only state changes; use `osp-board`.

## Procedure

Human attention is the scarce resource; this skill owns the only queue allowed to consume it.

1. **Files**: `.osp/inbox.jsonl` — append-only ticket events; **one writer per ticket id**: the requester writes `opened` / `answered` / `superseded`, and the route lead writes `reserved` / `released` / `expired` scheduling events and its own tickets. `.osp/triggers.jsonl` — external event intake; `route=ticket` triggers become inbox tickets when the route lead drains them. `~/.osp/attention.jsonl` — cross-project slot ledger (metadata only). `.osp/state.md` — `Enforcement` and `Health` rows. `.osp/plan.md` — the active session checklist.
2. **Ticket schema**:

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
| `presented_by` | who presented the question: the PM for a delivery item, or the route lead in a fallback |
| `proxy` | true when the presenter is not the question owner |
| `status` | open / answered / expired / withdrawn / superseded |

3. **Lifecycle**: `opened → answered | expired | withdrawn | superseded`. Tickets are append-only; current state is the last event for the same `id`. A **framing ticket** carries up to four question objects in `questions`; one grill round is one framing ticket and one touch, the next round supersedes the previous, so at most one framing ticket is open at a time.
4. **Mandatory vs consultation**: **Mandatory** (`human_required=true`) covers three-domain decisions, framing, merge, acceptance, risk, scope; default `block`. **Consultation** (`human_required=false`) is a reversible choice the agent is confident about but wants a second opinion on; default `proceed_with_recommendation` after 24 hours. A reversible choice the agent is fully confident about does **not** become a ticket; record it in the worklog. External triggers never open tickets directly; the route lead drains `route=am|ticket` from `.osp/triggers.jsonl` and opens the ticket itself.
5. **Presentation**: the owner presents in its channel; the Orca adapter supplies the transport. In a delivery item the PM worker lead is the single presenter (its own round `proxy: false`; a specialist's prepared round verbatim with `presented_by: pm`, `proxy: true`); router-level tickets (branch/workspace, merge, blocked item) are presented by the AM. The shared presentation contract is `../osp-workflow/dispatch.md`. A proxy presentation records `presented_by: <lead id>` and `proxy: true`; never silent, never rewritten.
6. **Slots**: limit **3**, configurable 2–5, counted per human, not per agent. An attention unit is a work item in `framing`, `awaiting_decision`, `awaiting_merge`, or `awaiting_acceptance`; batched T-small items share one slot, and agent-only execution does not hold a slot. When slots are full, the item enters `ready_for_attention`, ordered by `human_required` > deadline > age > value. When the acceptance queue exceeds **6**, stop dispatching new work. One item may have at most **3 open tickets**; consolidate beyond that. Unresponsive for **48 hours**: two-way items move to `parked`, one-way items stay `blocked`, and never infer consent.
7. **Global ledger**: the limit is shared across projects through `~/.osp/attention.jsonl`; only scheduling metadata is stored.

```
python scripts/osp_attention.py reserve --project <id> --item K<n> --ticket D<n>
python scripts/osp_attention.py release --slot s1 --reason "..."
python scripts/osp_attention.py expire
python scripts/osp_attention.py status
python scripts/osp_attention.py rebuild --scan <project-root> --scan <project-root>
python scripts/osp_attention.py digest --scan <project-root> --scan <project-root>
```

- `reserve` refuses at 3 active slots; the item is queued/parked, never overbooked; it is idempotent for the same project + item + ticket.
- `release` is idempotent; release when the ticket is answered, accepted, parked, or the item closes.
- `expire` frees reservations past their `expires_at` (default 48h).
- `rebuild` folds the ledger events; with `--scan` it reconstructs one unit per project + item from open inbox tickets and reports overflow as queued.
- `digest` renders `project_id/D<n>` (for example `proj-a/D12`), at most five items; ticket ids stay project-local.
- If the home ledger is unwritable, the script falls back to `.osp/attention.jsonl` with a warning and work continues.
- Never put project prompts or content in the ledger; ids only.

8. **Health and circuit**: `/osp-watchdog` checks the attention queue, the ledger, and the rest of the state. `degraded` (queue > 6, index drift, ledger fallback) means finish in flight and start no new dispatch; `frozen` (gate offline, one-way ticket > 48h, two bypass suspects) means stop and open a P0 ticket. Deterministic repairs are recorded; the rest go to the human.
9. **Who may interrupt**:

| Trigger | Situation | Mode |
|---|---|---|
| Router | Red mainline, data-loss risk, gate offline, security, blocked item | Immediate |
| Router | Branch merge decision | Immediate or checkpoint |
| Worker lead (PM) | Delivery requirement, scope, review outcome | Scheduled |
| Worker lead | Delivery decision, protocol approval | Scheduled; immediate when blocked |
| Anyone | Consultation ticket | Queue, 24-hour default |

Delivery product questions are always presented by the PM; router-level questions by the AM.

10. **Checkpoint digest**:

```
Checkpoint 17:30 · 3 slots full · 2 items queued
1. K37 requirement framing (D12) — recommend narrowing scope to X; about 5 minutes
2. K38 architecture one-way door (D13) — recommend option B; irreversible; due today 20:00
3. K39 Bug acceptance (D14) — evidence green; recommend accept
Reply: D12 agree, D13 choose B, D14 accept
```

Show at most 5 items; the rest are "N more not shown". Batch answers and "all recommendations except D13" are supported.

11. **Silence**: **Reversible work proceeds on silence; irreversible work blocks on silence.** A two-way consultation executes its recommendation at the deadline and records the assumption; one-way mandatory, acceptance, and merge tickets block indefinitely and never auto-execute.
12. **Failure handling**: Ambiguous answer → open a clarification ticket; do not guess. Stale ticket → `withdrawn` with a reason; release the slot if no other open ticket remains. Specialist floods → throttle and consolidate. Route-lead restart → rebuild slots from the board, inbox, and worklogs; no chat history is required.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Every ticket has a reversibility and a default action.
- Mandatory tickets never auto-execute.
- The slot count matches the global ledger.
- Every ticket records `presented_by` and `proxy`.
- The checkpoint digest is at most 5 items and supports batch answers.
- Teaching and explanation rules: `../osp-workflow/teaching.md`.

## Stop

- Stop when the ticket is answered, expired, withdrawn, or superseded.
- Never infer consent from silence; irreversible work blocks.
- No guess on an ambiguous answer; no ticket direct from external triggers; no writing project content to the ledger.
- Never self-accept.
