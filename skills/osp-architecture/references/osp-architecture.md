# OSP Architecture

## Overview

Architecture is a decision work item. It produces binding architecture
decisions — ADRs, TRD invariants, and a component-boundary map — not a product
feature and not code. A T-large Feature keeps its own architecture lane; this
workflow is for a standalone architecture decision.

The client owns the one-way-door decision and the ADR acceptance. The decision
gate needs a plain-language summary in the ADR before the ticket opens; the
style rules live in `../osp-workflow/teaching.md`.

## Entry

Run `/osp-triage` to record type `architecture`, family `decision`, size,
decision class, attention budget, links, and capabilities, and to create
`K<n>`.

## Route

`routes/architecture-decision.md` owns the stage table, owners, gates, and the
decision-support column. The route runs ten stages: intake -> framing ->
full-repo scan -> domain model -> codebase design -> architecture design ->
review -> decision -> propagation and write-back -> close.

UX is inserted after framing and before domain modeling only when the decision
is user-visible. Architecture has no execute/review code segment and no merge;
the client decision is the acceptance.

## Decision-class compression

- One-way door decisions run the full pipeline; review and the brief are never
  skipped.
- Two-way door decisions may skip review with a signed evidence gate that
  records why; the brief is still required.

## Gates

- Framing gate: the client confirms the decision question, scope, constraints,
  and acceptance.
- Review gate: a two-way-door decision may skip review with a signed evidence
  gate; a one-way door always runs review.
- Brief gate: before a decision ticket opens, the ADR carries a
  `## Plain-language summary`; no brief, no ticket. A one-way-door decision
  without a brief returns to design.
- Decision gate: the client owns the one-way door and the ADR acceptance; a
  rejected decision returns to design.
- Propagation gate: SAD views, decision log, ADR links, and docs index are
  updated; no open Blocker/High before close.
- Roundtable: an option comparison or a one-way-door stress test may be
  proposed (`../osp-workflow/roundtable.md`); the user decides, and it is never
  a gate.

## Primary documents

- `docs/adr/<yyyy-mm-dd>-<slug>.md` — the primary document, including the
  plain-language summary
- `docs/sad/05_building_block_view.md` / `08_crosscutting_concepts.md` — the
  affected SAD views, updated at write-back
- `docs/trd/<yyyy-mm-dd>-<change>.md` — a change-level technical requirement
  when the change needs one
- `docs/CONTEXT.md` when the decision changes the domain vocabulary

## Shared gates

- `../osp-workflow/protocol.md` — commit requests, worklog, review, write-back,
  and stage handoff; an architecture decision has no code merge and no separate
  acceptance gate.
- `../osp-workflow/teaching.md` — style rules and re-pitch protocol for all
  client-facing text.
- `../osp-workflow/roundtable.md` — trigger contract and evidence discipline
  for a suggested roundtable.

## Boundaries

- No product feature; use `osp-feature`.
- No code-changing refactor; use `osp-refactor`.
- No module interface design; use `osp-codebase-design`.
- No UX flows; record user-visible behavior in the PRD phase document.
- No code changes.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## References

- Route: `routes/architecture-decision.md`
- Shared gates: `../osp-workflow/protocol.md`
- Teaching: `../osp-workflow/teaching.md`
- Roundtable: `../osp-workflow/roundtable.md`
- Size rubric: `../osp-triage/triage.md`
- Architecture design method: `../osp-architecture-design/SKILL.md`
- Architecture scan method: `../osp-architecture-scan/SKILL.md`
- Domain model: `../osp-codebase-design/references/osp-domain-modeling.md`
- Codebase design: `../osp-codebase-design/SKILL.md`
