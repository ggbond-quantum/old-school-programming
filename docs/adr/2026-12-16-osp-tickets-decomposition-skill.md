---
id: adr-2026-12-16-osp-tickets-decomposition-skill
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-16
---

# ADR: Add osp-tickets as the decomposition-decision skill (amends ADR 2026-12-07)

- Date: 2026-12-16
- Status: accepted (client decision 2026-12-16: "开始实施")
- Amends: [ADR 2026-12-07 skill surface and external tool boundary](2026-12-07-skill-surface-and-external-tool-boundary.md) — decision 2's closing sentence "No new skill is added" is narrowed to the capability-routing trim it governed; every other decision stands, and decision 1's one-owner-per-rule principle motivates this ADR.

## Context

Today only `skills/osp-mvp/routes/mvp-greenfield.md` stage 12 owns explicit
decomposition rules (1 foundation + 2-5 vertical-slice children, <=6 total).
`feature-agile.md` dispatches a T-medium Spec to one engineer handoff;
`feature-refactor.md` and `bug-refactor.md` land behavior as one final batch.
When a T-medium's criteria cluster into independently verifiable behaviors, or
the work exceeds one builder context, no owned rule tells the PM to slice, and
the handoff budget (`protocol.md` "Stage convergence and handoff budget": at
most two dispatches per role per stage) silently forces an oversized handoff.
The tracer-bullet / to-tickets method (mattpocock/skills `to-tickets`) is a
reference, not a dependency (ADR 2026-12-07); OSP must absorb its rules.
Adding a skill is a one-way door: the 2026-12-11 demotion ADR set the precedent
that skill-surface changes need a client decision.

## Decision

1. **Add `skills/osp-tickets/`** as a registered skill invoked by the PM
   (worker lead). It owns the decomposition decision only: when to slice,
   slice validity, and the wide-refactor exception. Outputs: child Spec
   skeletons (`parent: K<n>`) or behavior tickets inside the parent Spec, with
   `blocked_by` edges and per-slice acceptance criteria and verification.
2. **Absorb the tracer-bullet rules as OSP-owned:** a slice is a narrow
   complete path through all layers, independently verifiable with its own
   evidence, and fits one fresh builder context; prefactor first when needed.
   Wide-refactor exception: structural work slices as expand -> migrate
   batches -> contract with the baseline green per batch, never as vertical
   behavior slices.
3. **Triggers:** feature-agile T-medium before implement (criteria cluster
   into >=2 independently verifiable behaviors OR work exceeds one builder
   context -> sequential child Specs via the existing Child delivery section);
   feature-refactor / bug-refactor behavior stage (multiple behavior tickets
   when criteria cluster independently; a single-root-cause Bug fix stays one
   batch); mvp-greenfield stage 12 slice validity (child caps unchanged).
4. **Ownership elsewhere is unchanged:** ticket-graph execution stays in
   `osp-implement-spec` (2026-12-07 decision 6); TDD, route sizing, and
   parent-branch mode stay in `osp-build`; size rubrics and child caps stay in
   `osp-triage`; dispatch mechanics stay in the osp-dispatch contract.
5. **Session model:** a slice is a ticket or child Spec within one item. Each
   slice's engineer handoff opens its own fresh window (`--chat new`) in the
   item worktree; slices run sequentially, one writer per worktree. Never a
   per-slice K number, branch, or worktree.
6. **Amend 2026-12-07 decision 2 narrowly:** "No new skill is added" governed
   the capability-routing trim; any future skill addition needs a client ADR.

## Plain-language summary (mandatory, ≤ 150 words)

Right now only the MVP workflow has written rules for splitting big work into
small pieces. A medium Feature goes to one builder in one go, even when it
contains several independent behaviors; a large refactor lands all behavior in
one final batch. This decision adds one small skill, osp-tickets, that the PM
uses before implementation to decide whether and how to slice. Each slice must
be a complete, independently testable path that fits one fresh builder
session. Structural refactors keep their expand/migrate/contract batches
instead. Nothing else moves: builders still work in the item's one branch and
worktree, and each slice just gets its own fresh chat window. The cost is one
new skill and a PM check before implementation; the benefit is smaller,
verifiable handoffs instead of oversized ones.

## Alternatives considered

- Write slicing rules inside each route — rejected: four copies with no single
  owner; violates one-owner-per-rule (ADR 2026-12-07 decision 1).
- Mandatory slicing for every T-medium/T-large — rejected: wide refactors
  slice structurally, not vertically; single-root-cause Bug fixes need no
  slicing; forced slicing adds ceremony without verification value.
- Re-register osp-dispatch as a skill and fold slicing into it — rejected:
  dispatch is a lead-loaded contract, not user-invocable (2026-12-11 demotion
  criterion); its three-way duplication needs its own ADR.

## Consequences

- Positive: the PM gets one owned slicing decision; builder handoffs fit one
  context; T-large behavior lands as reviewable RED/GREEN tickets.
- Negative / costs: one more skill on the surface; route wording and pinned
  tests need updates; decomposition adds a PM step before implement.
- Follow-ups: implement per `docs/specs/2026-12-16-osp-tickets.md` after client
  acceptance; a separate ADR for the osp-dispatch / orca-adapter / protocol
  contract duplication; write back SAD 05/09/12, the decision log, and the
  docs index.
