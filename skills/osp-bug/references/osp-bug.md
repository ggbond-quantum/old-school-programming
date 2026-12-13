# OSP Bug

## Overview

Bug is the delivery/evidence workflow for existing behavior that is wrong. It is
one of the six type workflows; the shared contracts live in
`../osp-workflow/protocol.md`, and `osp-triage` owns the type/size routing
record. The lifecycle is intake -> framing -> RED reproduce -> fix -> GREEN
regression -> review -> accept -> writeback -> close.

## Entry

Run `/osp-triage` to record type `bug`, severity (P0/P1/P2), family, size,
decision class, attention budget, links, capabilities, and `--parent` when the
item is a child; create `K<n>` and move it to `doing`. Then use the Bug rubric
in `../osp-triage/triage.md` and choose the lane.

## Size route

| Size | Lane | Notes |
|---|---|---|
| T-small | `routes/bug-agile.md` | `.osp/plan.md` is the primary document; client confirmation is batched |
| T-medium | `routes/bug-agile.md` | Bug Spec from `templates/spec/bug-spec.md`; one framing confirmation |
| T-large | `routes/bug-refactor.md` | refactor discovery, behavior baseline, target design, decision, structural batches, fix batch, propagation, integrated acceptance |

A T-large Bug uses the refactor method; it does not switch to
`osp-architecture`. It is one parent Spec, one parent branch
(`fix/K<n>-<slug>`), and one merge, with no child Ks. The structural batches are
behavior-preserving; the defect fix is the final batch.

## Gates

- Entry gate: a recorded failure signature is required. A Bug with no recorded
  signature is not a Bug; return to problem definition or triage it as a
  Feature.
- Framing gate: `osp-bug-framing` records observed vs expected, expectation
  source, affected modules, acceptance, and severity; the client confirms once.
- RED gate: the `osp-build` TDD loop records the failing test or deterministic
  reproduction before the fix.
- Root cause gate: the causal chain is recorded before GREEN.
- GREEN gate: the regression passes and stays; the full suite is green.
- Baseline gate: T-large records `## Behavior baseline` before the structural
  batches, with the known defect path marked.
- Target gate: T-large designs the target before batches; a one-way target
  needs an ADR and the client decision.
- Review gate: the reviewer evidence check always runs; deep code review is
  mandatory for cross-module, public-interface, security, or data-loss changes;
  T-large adds the refactor lens.
- Merge+accept gate: one combined ticket for T-small/T-medium; T-large adds
  integrated acceptance of the ticket set.
- Done gate: the type-aware done gate in `../osp-workflow/protocol.md`.

## Artifacts

- T-small: `.osp/plan.md` with the RED evidence and a one-line root cause.
- T-medium: `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`.
- T-large: parent Bug Spec plus the impact scan, behavior baseline, ADR(s), and
  SAD/change-TRD deltas; no child Specs.

## Child handoffs

- A non-deterministic failure creates a diagnostic Experiment child
  (`osp-experiment`, `--parent K<bug>`, `blocked_by` the Bug), capped at T-medium;
  a T-large diagnosis re-grades the Bug to its refactor lane. The Bug stays
  `blocked` until the finding returns.
- A scope change creates a Feature child (`--parent K<bug>`, `blocked_by` the
  scope-change framing decision); the Bug type never changes in place.
- A duplicate links `informed_by` the canonical Bug and closes with
  `duplicate-of K<n>`.

## Boundaries

- No Bug without a recorded failure signature.
- No product feature work; use `osp-feature`.
- No standalone refactor type; the refactor method is used inside the T-large
  lane only.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## References

- Agile lane: `routes/bug-agile.md`
- Refactor lane: `routes/bug-refactor.md`
- Shared gates: `../osp-workflow/protocol.md`
- Size rubric: `../osp-triage/triage.md`
- Framing method: `../osp-bug-framing/SKILL.md`
- RED/GREEN method: `../osp-build/references/osp-tdd.md`
- Refactor method: `../osp-refactor/SKILL.md`
- Bug Spec template: `templates/spec/bug-spec.md`
- Lane skills: `osp-baseline`, `osp-doc-review`, `osp-propagate`,
  `osp-integrated-acceptance`
