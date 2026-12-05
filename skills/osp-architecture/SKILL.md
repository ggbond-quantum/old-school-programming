---
name: osp-architecture
description: 'Run an Architecture work item: a standalone structural decision that produces ADRs, TRD invariants, and a component-boundary map, with no product feature. Use when the client asks for an architecture decision, a migration shape, or a system boundary. Not for a Feature that needs architecture work (use osp-feature, whose T-large lane owns it), module interface design (osp-codebase-design), or code changes.'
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

Run `/osp-triage` to record type `architecture`, family `decision`, size,
decision class, attention budget, links, and capabilities, and to create
`K<n>`.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Gate | Decision-support |
|---|---|---|---|---|---|---|
| 1 | Intake | AM / architect | client question | `K<n>`, scope, decision question, decision class | triage recorded; class = one-way / two-way | — |
| 2 | Full-repo scan | architect | repo at HEAD | `.osp/context/architecture-scan.md` + receipt | every assertion carries `file:line` evidence | checkpoint explanation |
| 3 | Domain model | architect | scan, client vocabulary | `docs/CONTEXT.md` + glossary delta | delta uses the glossary, not private synonyms | checkpoint explanation |
| 4 | Codebase design | architect | scan, glossary | TRD module/seam map + conventions delta | deep-module boundaries justified | checkpoint explanation |
| 5 | Architecture design | architect | stage 2–4 outputs | TRD spine + NFR sweep + component map + **ADR draft with brief** | design procedures followed; brief written | checkpoint explanation |
| 6 | Review | reviewer | ADR/TRD drafts | consistency verdict | **brief presence and quality checked**; ADR/TRD consistent | — |
| 7 | Decision | client | reviewed ADR + brief | one-way-door ticket; ADR accepted | **brief gate**: no brief, no ticket | brief = gate |

UX is inserted only when the decision is user-visible. The design procedures
are `osp-domain-modeling`, `osp-codebase-design`, and
`osp-architecture-design`; this workflow owns the decision item and its gates.

## Decision-class compression

One pipeline; the decision class recorded at intake controls compression:

- **Two-way door**, reversible small decision: the AM may skip the review
  stage by signing an evidence gate that records why review is unnecessary.
  The brief is still required.
- **One-way door**: the full pipeline runs; review and the brief are never
  skipped. A one-way-door decision that arrives without a brief returns to
  stage 5 — the reviewer blocks the ticket, it does not reach the client.
- **Option comparison (stage 5)**: when two or more viable designs remain at
  the option checkpoint, the AM **must propose** a roundtable to weigh them
  (`architect`, `engineer`, `dev`; scenario 2 in `../osp-workflow/roundtable.md`).
  The user decides; it is never a gate and never a ticket.
- **One-way-door stress test**: before the stage-7 ticket opens, the AM
  **must propose** a stress-test roundtable to attack the emerging decision
  (`architect`, `engineer`, `reviewer`; scenario 3 in
  `../osp-workflow/roundtable.md`, independent mode suggested). The user
  decides whether to convene; it is never a gate and never a ticket.
  Evidence-backed conclusions feed the ADR's brief through the AM handoff —
  the room never writes the ADR.

## The decision brief

Before the stage-7 ticket opens, the ADR carries a `## Plain-language summary`
section (≤ 150 words, beginner reader) that states **why** the decision is
being made. The ticket carries a reference to that section; the brief text
never lives in the ticket event. The brief follows the style rules in
`../osp-workflow/teaching.md`. The client decides from the ADR and the brief,
not from chat history.

## Checkpoint explanations

Stages 2–5 have no client in the loop. When the AM presents their artifacts at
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

- `../osp-workflow/protocol.md` — commit requests, worklog, review, merge,
  accept, stage handoff.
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
