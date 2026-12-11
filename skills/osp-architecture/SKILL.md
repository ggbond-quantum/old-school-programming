---
name: osp-architecture
description: '[Design & refactoring] Run an Architecture work item: scan the repository for architecture decisions with file:line evidence, produce the architecture spine (paradigm, binding invariants, NFR coverage, component-boundary map, ADRs), or record a standalone structural decision, migration shape, or system boundary. Use when the client asks to scan the architecture, make an architecture decision, or define a migration shape or boundary. Not for module interface design (osp-codebase-design) or code changes.'
---

# OSP Architecture

## Overview

Architecture is a decision work item. It produces binding architecture
decisions — ADRs, TRD invariants, and a component-boundary map — not a product
feature and not code. A T-large Feature keeps its own architecture lane; this
workflow is for a standalone architecture decision.

The client owns the one-way-door decision and the ADR acceptance. Because that
decision is human-exclusive, every decision ticket arrives with a
**decision-support brief** written into the ADR before the ticket opens; the
brief is gate-enforced. Teaching and explanation rules live in
`../osp-workflow/teaching.md`.

## First step

The client starts this route with you directly; there is no router or PM above
you. Run `/osp-triage` to record type `architecture`, family `decision`, size,
decision class, attention budget, links, and capabilities, and to create
`K<n>`.

## Route

`routes/architecture-decision.md` owns the stage table, owners, gates, and the
decision-support column. The route runs ten stages: intake → framing →
full-repo scan → domain model → codebase design → architecture design →
review → decision → propagation and write-back → close.

UX is inserted after framing and before domain modeling only when the decision
is user-visible. Architecture has no execute/review code segment and no merge;
the client decision is the acceptance.

## Decision-class compression

One pipeline; the decision class recorded at intake controls compression:

- **Two-way door**, reversible small decision: the decision lead may skip the
  review stage by signing an evidence gate that records why review is
  unnecessary. The brief is still required.
- **One-way door**: the full pipeline runs; review and the brief are never
  skipped. The brief gate is absolute: no brief, no ticket. A one-way-door
  decision that arrives without a brief returns to stage 6 — the reviewer
  blocks the ticket, it does not reach the client.
- **Option comparison (stage 6)**: when two or more viable designs remain at
  the option checkpoint, the decision lead **must propose** a roundtable to weigh them
  (`architect`, `engineer`, `dev`; scenario 2 in `../osp-workflow/roundtable.md`).
  The user decides; it is never a gate and never a ticket.
- **One-way-door stress test**: before the stage-8 ticket opens, the decision
  lead **must propose** a stress-test roundtable to attack the emerging decision
  (`architect`, `engineer`, `reviewer`; scenario 3 in
  `../osp-workflow/roundtable.md`, independent mode suggested). The user
  decides whether to convene; it is never a gate and never a ticket.
  Evidence-backed conclusions feed the ADR's brief through the decision lead —
  the room never writes the ADR.

## The decision brief

Before the stage-8 ticket opens, the ADR carries a `## Plain-language summary`
section (≤ 150 words, beginner reader) that states **why** the decision is
being made. The ticket carries a reference to that section; the brief text
never lives in the ticket event. The brief follows the style rules in
`../osp-workflow/teaching.md`. The client decides from the ADR and the brief,
not from chat history.

## Checkpoint explanations

Stages 3–6 have no client in the loop. When the decision lead presents their artifacts at
a checkpoint, attach a plain-language what / why / next note per
`../osp-workflow/teaching.md`. Suggestion-level; no brief, no gate.

## Primary documents

- `docs/adr/<yyyy-mm-dd>-<slug>.md` — the primary document, including the
  plain-language summary
- `docs/sad/05_building_block_view.md` / `08_crosscutting_concepts.md` — the
  affected SAD views, updated at write-back
- `docs/trd/<yyyy-mm-dd>-<change>.md` — a change-level technical requirement
  when the change needs one
- `docs/CONTEXT.md` when the decision changes the domain vocabulary
- No product PRD.

## Shared gates

- `../osp-workflow/protocol.md` — commit requests, worklog, review, write-back,
  and stage handoff; an architecture decision has no code merge and no separate
  acceptance gate.
- `../osp-workflow/teaching.md` — style rules and re-pitch protocol for all
  client-facing text.
- `../osp-workflow/roundtable.md` — trigger contract and evidence discipline
  for the suggested stress-test roundtable.
- The client owns the one-way-door decision and the ADR acceptance.

## Boundaries

- No product feature; use `osp-feature`.
- No code-changing refactor; use `osp-refactor`.
- No module interface design; use `osp-codebase-design`.
- No UX flows; use `osp-ux` when user-visible.
- No code changes.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| architecture-design | `references/osp-architecture-design.md` | `osp-architecture-design` |
| architecture-scan | `references/osp-architecture-scan.md` | `osp-architecture-scan` |
