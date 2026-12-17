---
name: osp-attention
description: '[Process & team] The attention protocol: create decision tickets, apply mandatory vs consultation rules, schedule the three attention slots, present checkpoint digests, and enforce the silence defaults. Use when a route lead opens, answers, expires, or presents attention tickets.'
---

# OSP Attention

## Trigger

- Open, answer, expire, withdraw, or supersede an attention ticket; present a
  checkpoint digest; apply deadlines/defaults. Not for board-only state changes (`osp-board`).

## Procedure

This skill owns the only queue allowed to consume human attention.

1. **Files**: `.osp/inbox.jsonl` — append-only ticket events, one writer per id
   (requester: `opened`/`answered`/`superseded`; route lead:
   `reserved`/`released`/`expired` + its own tickets). `.osp/triggers.jsonl` —
   external intake (`route=ticket` drained into inbox). `~/.osp/attention.jsonl`
   — cross-project slot ledger (metadata only). `.osp/state.md` —
   `Enforcement`/`Health`; `.osp/plan.md` — session checklist.
2. **Ticket schema** (`D<n>` / `K<n>`):

| Field | Meaning |
|---|---|
| `type` | product / architecture / algorithm / acceptance / merge / risk / scope / framing |
| `human_required` | true → default action must be `block` |
| `reversibility` | two-way / one-way |
| `question` / `options` | one sentence; label / summary / consequence |
| `questions` | framing ticket: up to four objects (`id`/`question`/`options`/`recommendation`/`blocking`) |
| `recommendation` / `why` | recommendation and rationale, at most two lines |
| `evidence` / `blast_radius` | docs, commits, test output; what a wrong call affects |
| `deadline` / `default_action` | deadline; what happens on silence |
| `requester` / `channel` | who opened it; where the conversation happens |
| `presented_by` / `proxy` | presenter (PM for a delivery item, route lead in fallback); true when not the question owner |
| `status` | open / answered / expired / withdrawn / superseded |

3. **Lifecycle**: `opened → answered | expired | withdrawn | superseded`;
   append-only, last event wins. One grill round = one framing ticket (≤4
   question objects) = one touch; the next round supersedes, so ≤1 framing open.
4. **Mandatory vs consultation**: mandatory (`human_required=true`) covers
   three-domain decisions, framing, merge, acceptance, risk, scope; default
   `block`. Consultation (`human_required=false`) is a reversible choice needing
   a second opinion; default `proceed_with_recommendation` after 24h. A fully
   confident reversible choice is worklog-only, not a ticket. External triggers
   never open tickets directly; the route lead drains `route=am|ticket`.
5. **Presentation**: no interaction mode or relay role; the owner presents over Orca
   in its channel. Delivery: the PM is the single client interface, presenting a
   specialist's prepared round verbatim; specialists never open a client channel;
   router-level tickets: the router (`am`) presents. Own round `proxy: false`; a
   presented round: `presented_by: pm` (or fallback lead id), `proxy: true`, never
   rewritten/reordered/extended/silent; ask within budget and an active slot; the
   lead writes Q&A to note/worklog — files are the truth, leads read files not chat.
6. **Slots**: limit **3** (configurable 2–5), per human not per agent. A unit is
   an item in `framing`/`awaiting_decision`/`awaiting_merge`/`awaiting_acceptance`;
   batched T-small share one slot, agent-only holds none. When full, items queue
   in `ready_for_attention` by `human_required` > deadline > age > value.
   Acceptance queue over **6** stops dispatch; one item holds ≤**3 open tickets**.
   Unresponsive **48h**: two-way → `parked`, one-way `blocked`; never infer consent.
7. **Global ledger** (`~/.osp/attention.jsonl`, shared across projects):

```
python scripts/osp_attention.py reserve --project <id> --item K<n> --ticket D<n>
python scripts/osp_attention.py release --slot s1 --reason "..."
python scripts/osp_attention.py expire
python scripts/osp_attention.py status
python scripts/osp_attention.py rebuild --scan <project-root> --scan <project-root>
python scripts/osp_attention.py digest --scan <project-root> --scan <project-root>
```

`reserve` refuses at 3 active slots (queued/parked, never overbooked),
idempotent per project+item+ticket; `release` idempotent; `expire` frees past
`expires_at` (default 48h); `rebuild --scan` reconstructs one unit per
project+item from open inbox tickets; `digest` renders `project_id/D<n>`, ≤5
items, ids project-local. Unwritable home ledger falls back to
`.osp/attention.jsonl` (warning).

8. **Health and circuit**: `/osp-watchdog` owns the normal/degraded/frozen
   circuit (`../osp-watchdog/SKILL.md`); degraded finishes in-flight work without
   new dispatch, frozen stops and opens a P0 ticket.
9. **Who may interrupt**:

| Trigger | Situation | Mode |
|---|---|---|
| Router | Red mainline, data-loss risk, gate offline, security, blocked item | Immediate |
| Router | Branch merge decision | Immediate or checkpoint |
| Worker lead (PM) | Delivery requirement, scope, review outcome | Scheduled |
| Worker lead | Delivery decision, protocol approval | Scheduled; immediate when blocked |
| Anyone | Consultation ticket | Queue, 24-hour default |

10. **Checkpoint digest**: ≤5 items (the rest "N more not shown"); batch answers
    and "all recommendations except D13" are supported.

```
Checkpoint 17:30 · 3 slots full · 2 items queued
1. K37 requirement framing (D12) — recommend narrowing scope to X; about 5 minutes
2. K38 architecture one-way door (D13) — recommend option B; irreversible; due today 20:00
Reply: D12 agree, D13 choose B
```

11. **Silence**: reversible work proceeds on silence; irreversible blocks. A
    two-way consultation runs its recommendation at the deadline, recording the
    assumption; one-way tickets block indefinitely.
12. **Failure handling**: ambiguous answer → clarification ticket, no guess;
    stale ticket → `withdrawn` + reason, release slot if none other open; floods →
    throttle/consolidate; restart → rebuild slots from board/inbox/worklogs.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Every ticket has a reversibility, default action, `presented_by`, and `proxy`; mandatory
  tickets never auto-execute; slots match the global ledger; digest ≤5 items, batch answers.
- Teaching and explanation rules: `../osp-workflow/teaching.md`.

## Stop

- Stop when the ticket is answered, expired, withdrawn, or superseded.
- No guess on an ambiguous answer. Never self-accept.