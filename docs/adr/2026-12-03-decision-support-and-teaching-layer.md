---
id: adr-2026-12-03-decision-support-and-teaching-layer
type: adr
work_item: K57
status: accepted
supersedes: null
owner: architect
created: 2026-12-03
---

# ADR: Decision-support and teaching layer for the Architecture and Algorithm routes

- Date: 2026-12-03
- Status: accepted; the "no new artifact types" constraint amended 2026-12-05 per [ADR 2026-12-05-roundtable-and-minutes](2026-12-05-roundtable-and-minutes.md)

## Context

The five-workflow split ([2026-12-03-five-workflow-split](2026-12-03-five-workflow-split.md)) left `osp-architecture` and `osp-algorithm` with basic content only; their detailed stage tables were deferred to this session. Both routes are **decision** work items where the client owns the binding calls: the one-way-door ticket (Architecture) and the metric, protocol, and verdict gates (Algorithm). The TRD makes product/architecture/algorithm human-exclusive, so a client who cannot understand a decision is a workflow failure, not a user failure.

Two existing pieces are passive: `osp-why` explains on demand (blocked/restate/replay) and `docs/CONTEXT.md` holds the domain glossary. The external reference for this design is Matt Pocock's `teach` skill (stateful teaching workspace: MISSION, learning records, lessons, glossary) and `wait-what` (re-pitch protocol: context, simplified language, glossary routing). The full teaching workspace conflicts with established OSP decisions: process memory is gitignored, durable output is PRD/Spec only, and beginners must not carry an infrastructure threshold.

Constraints: one AM entry, shared `osp-workflow/protocol.md` gates, teaching depth fixed at beginner level (ASD-STE-style language, one-sentence term explanations), no new artifact types, no user-level modeling.

## Decision

1. **Two layers, separately owned.** The **decision-support layer** equips the client for one binding call; it is part of each route's gate mechanics. The **teaching layer** builds understanding across sessions; it is suggestion-level and thin. The layers share style rules but never share ownership: brief requirements live in the route files, style rules live in one shared contract.
2. **Decision brief as a gate.** Every client decision point opens its decision ticket only after a **plain-language brief** is written into the primary document (ADR or Algorithm Note). The brief has three fixed pieces: (a) a plain-language restatement of what the gate is asking, (b) a candidate trade-off table (candidates for the metric gate, protocol points for the protocol gate, adopt/reject/iterate consequences for the verdict), and (c) 1–3 self-check questions the client should ask themselves. Budget: ≤ 150 words per brief. The ticket carries a reference to the document section; the brief text never lives in the ticket event. The reviewer checks brief presence and quality at the evidence gate.
3. **Plain-language summary sections in templates.** `templates/adr/adr.md` and `templates/spec/algorithm-note.md` gain a mandatory `## Plain-language summary` section (≤ 150 words, beginner reader, states why the decision was made). For Architecture, the one-way-door brief is this section. For Algorithm, the metric/protocol/verdict briefs live in their own sections' brief notes and roll up into the summary.
4. **Route stage tables.** `osp-architecture` keeps its 7-stage spine, deepened per stage with inputs / outputs / gate / decision-support columns; the "basic content" disclaimer is removed. `osp-algorithm` renders its 9 steps as the same stage-table form. Both route files own their brief requirements and reference the shared teaching contract for style.
5. **Decision-class compression (Architecture).** One pipeline; the decision class controls compression. A two-way-door reversible small decision may skip review by AM-signed evidence gate (existing rule); a one-way-door decision runs the full pipeline and never skips review or the brief.
6. **Checkpoint explanations.** Architecture stages 2–5 (scan, domain model, codebase design, architecture design) have no client in the loop; their decision-support is a suggestion-level plain-language "what / why / next" note when the AM presents intermediate artifacts at a checkpoint. No brief, no gate.
7. **Shared teaching contract.** `skills/osp-workflow/teaching.md` (alongside `protocol.md`) owns the style rules — ASD-STE-style short sentences and active voice, one-sentence explanation on first appearance of any term, vocabulary source `docs/CONTEXT.md`, brief word budget — and the **re-pitch protocol**: when the client signals a message did not land, the agent stops, acknowledges it, re-pitches with a short context of where the work stands, simplified language, and glossary routing; it never modifies files while explaining.
8. **`osp-why` extension.** `osp-why` gains a fourth capability — re-pitch the current decision or stage — and its restatement rules reference `teaching.md` instead of duplicating them. `osp-why` stays the single explanation channel; no separate repitch skill.

## Alternatives considered

- **A full teaching workspace (Matt Pocock `teach`)** — rejected: stateful MISSION/learning-record/lesson directories violate the durable-output decision and add an infrastructure threshold beginners cannot carry.
- **Inline teaching rules in each route only** — rejected: three consumers (two routes + `osp-why`) would drift; the style rules are genuinely shared.
- **Brief text inside the ticket event** — rejected: tickets are append-only JSONL; a 150-word prose blob bloats the attention ledger and cannot be revised. Writing the brief into the document before the ticket also puts it inside review scope.
- **All teaching behavior as suggestions only, no brief gate** — rejected: without a brief, the client's human-exclusive decision right is ceremonial; the TRD success criteria require a fresh session to continue without chat history.
- **Teaching depth scaled by work-item size** — rejected: "how much background a decision-maker needs" is not a function of item size; a T-small one-way door needs the full brief.
- **A separate `osp-repitch` skill** — rejected: the re-pitch protocol is three sentences; `osp-why` already owns the explanation channel and the reason-code vocabulary.

## Consequences

- Positive: every client-owned gate arrives with an informed decision surface; the brief is durable and reviewable; the teaching layer stays one thin file plus an `osp-why` capability; beginners get a consistent language contract across routes.
- Negative / costs: two templates and two route files grow; reviewers take on brief-quality checks; briefs add writing effort per decision ticket.
- Follow-ups: implementation tracked by [2026-12-03-architecture-algorithm-route-deepening](../specs/2026-12-03-architecture-algorithm-route-deepening.md). Explicitly out of scope: teaching in the T-large Feature architecture lane (it benefits indirectly through `teaching.md`), a real Architecture/Algorithm pilot (deferred, as with the Bug route), and the plugin rebuild (deferred until workflow sessions land).

## Refs

- Five-workflow split: [2026-12-03-five-workflow-split.md](2026-12-03-five-workflow-split.md)
- Bug route structure (session precedent): [2026-12-03-bug-route-structure.md](2026-12-03-bug-route-structure.md)
- TRD attention protocol (tickets, checkpoints): [03-attention-protocol.md](../sad/06_runtime_view.md)
- TRD lifecycle and gates: [02-lifecycle-and-gates.md](../sad/06_runtime_view.md)

## Amendment (2026-12-05)

One constraint above is amended in part by
[ADR 2026-12-05-roundtable-and-minutes](2026-12-05-roundtable-and-minutes.md):
the "no new artifact types" rule no longer holds for **meeting minutes**. A
roundtable session (`osp-party-mode`, now with must-propose triggers and
evidence discipline) may record its output as a durable minutes document at
`docs/meetings/<date>-<slug>.md` (`templates/process/minutes.md`), and its
evidence-backed conclusions serve as plain-language brief material for this
ADR's decision gates. The two-layer model, the brief gate, the word budget,
and every other artifact-type boundary are unchanged; the roundtable still
never writes ADR/TRD/Spec directly.
