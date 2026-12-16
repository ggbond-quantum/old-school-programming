# OSP Bug

Bug is the delivery/evidence workflow for existing behavior that is wrong. It is
one of the four type workflows; shared contracts live in
`../osp-workflow/protocol.md`, and `osp-triage` owns the type/size routing
record. Lifecycle: intake -> framing -> RED reproduce -> fix -> GREEN regression
-> review -> accept -> writeback -> close.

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
| T-large | `routes/bug-refactor.md` | refactor discovery, behavior baseline, target design, decision, structural batches, fix tickets, propagation, integrated acceptance |

A T-large Bug uses the refactor method; it does not switch type. It is one
parent Spec, one parent branch (`fix/K<n>-<slug>`), and one merge, with no child
Ks. The structural batches are behavior-preserving; the defect fix is the final
batch.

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
- T-large gates: baseline, target, and integrated acceptance per
  `routes/bug-refactor.md` ("T-large refactor lane gates").
- Review, commit, merge+accept, and done gates: the Bug review matrix in
  `../osp-workflow/review.md` and the shared gates in
  `../osp-workflow/protocol.md`; the worker lead never signs the
  evidence gate.

## Artifacts

- T-small: `.osp/plan.md` with the RED evidence and a one-line root cause.
- T-medium: `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`.
- T-large: parent Bug Spec plus the impact scan, behavior baseline, ADR(s), and
  SAD/change-TRD deltas; no child Specs.

## Child handoffs

A Bug child keeps the Bug `blocked` with a wake condition and closes after the
child.

- A non-deterministic failure creates a diagnostic Experiment child
  (`osp-experiment`, `--parent K<bug>`, `blocked_by` the Bug), capped at T-medium;
  a T-large diagnosis re-grades the Bug to its refactor lane. The Bug stays
  `blocked` until the finding returns.
- A scope change creates a Feature child (`--parent K<bug>`, `blocked_by` the
  scope-change framing decision); the Bug type never changes in place.
- A derived defect is a new Bug linked `informed_by`.
- A duplicate links `informed_by` the canonical Bug and closes with
  `duplicate-of K<n>`.

## P0 containment (Bug)

- When the mainline is already red, a containment revert or fix-forward merge is
  allowed without RED for the revert itself.
- Re-landing the fix requires RED -> GREEN; review and acceptance are never
  skipped.
- The containment merge is the only exception to "one merge per parent" and
  counts against the T-large budget (3-4 touches with containment).

## Boundaries

- No Bug without a recorded failure signature.
- No product feature work; use `osp-feature`.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance.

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
