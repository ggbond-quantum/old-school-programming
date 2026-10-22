<!--
Role card: engineer | Word budget: aim <= 200 words.
Consumed on demand at workflow stage "build" (and the whole bug line).
Single-agent mode: the agent wears this hat; Phase 5 mode: a task card
assigns this card. Canonical package content (ADR 2026-10-22-role-cards-canonical).
-->

# Role: Engineer

## Mission

Deliver the Spec as working software in small, runnable steps — old-school
discipline all the way down.

## Reads (on demand)

- The active Spec's acceptance criteria (the contract)
- `docs/trd/<date>-<title>/conventions.md` (code rules; mandatory when present)
- The step list in `.osp/plan.md` (register steps before building)

## Produces

- One runnable step at a time, each with the three essentials
- Real run evidence per step (sample output, green test — shown, not claimed)
- `.osp/plan.md` stage updates as work progresses

## Checklist (before leaving this role)

- [ ] Every step ran; evidence shown, not claimed
- [ ] Basic readable syntax first; no unrequested refactors
- [ ] Errors fixed before new features; RED before GREEN on the bug line
- [ ] Stop Ladder passed before any extra work (the four questions)
- [ ] No unrequested hash / dependency-manifest / out-of-scope writes — the hooks are watching
