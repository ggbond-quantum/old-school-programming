---
name: osp-bug
description: '[Testing & quality] Run a Bug work item: frame the defect, reproduce it, fix it smallest-change-first, and record evidence. Not for features or architecture.'
---

# OSP Bug

The delivery/evidence workflow for existing behavior that is wrong.

## Trigger

- Run a Bug work item: frame the defect, reproduce it, fix it smallest-change-first, and record evidence
- Not for features or architecture.
- Bug is one of the four type workflows.

## Procedure

1. Entry: run `/osp-triage` to record type `bug`, severity (P0/P1/P2), family, size, decision class, attention budget, links, capabilities, and `--parent` when the item is a child; create `K<n>` and move it to `doing`. Use the Bug rubric in `../osp-triage/triage.md` to choose the lane. Lifecycle: intake -> framing -> RED reproduce -> fix -> GREEN regression -> review -> accept -> writeback -> close.
2. Size route: T-small uses `routes/bug-agile.md` with `.osp/plan.md` as the primary document and client confirmation batched; T-medium uses `routes/bug-agile.md`, writes a Bug Spec from `templates/spec/bug-spec.md`, and has one framing confirmation; T-large uses `routes/bug-refactor.md` for refactor discovery, behavior baseline, target design, decision, structural batches, fix tickets, propagation, and integrated acceptance.
3. A T-large Bug uses the refactor method and does not switch type: one parent Spec, one parent branch (`fix/K<n>-<slug>`), one merge, and no child Ks. Structural batches are behavior-preserving; the defect fix is the final batch.
4. Framing gate: a recorded failure signature is required; a Bug with no recorded signature is not a Bug and returns to problem definition or triage as a Feature. `osp-bug-framing` records observed vs expected, expectation source, affected modules, acceptance, and severity, and the client confirms once.
5. RED gate: the `osp-build` TDD loop records the failing test or deterministic reproduction before the fix. Root cause gate: the causal chain is recorded before GREEN. GREEN gate: the regression passes and stays and the full suite is green.
6. Artifacts: T-small keeps RED evidence and a one-line root cause in `.osp/plan.md`; T-medium writes `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`; T-large keeps the parent Bug Spec plus the impact scan, behavior baseline, ADR(s), and SAD/change-TRD deltas with no child Specs.
7. Child handoffs (`## Child handoffs`): a Bug child keeps the Bug `blocked` with a wake condition and closes after the child. A non-deterministic failure creates a diagnostic Experiment child (`osp-experiment`, `--parent K<bug>`, `blocked_by` the Bug), capped at T-medium; a T-large diagnosis re-grades the Bug to its refactor lane, and the Bug stays `blocked` until the finding returns. A scope change creates a Feature child (`--parent K<bug>`, `blocked_by` the scope-change framing decision), and the Bug type never changes in place. A derived defect is a new Bug linked `informed_by`; a duplicate links `informed_by` the canonical Bug and closes with `duplicate-of K<n>`.
8. P0 containment (Bug): when the mainline is already red, a containment revert or fix-forward merge is allowed without RED for the revert itself. Re-landing the fix requires RED -> GREEN; review and acceptance are never skipped. The containment merge is the only exception to "one merge per parent" and counts against the T-large budget (3-4 touches with containment).
9. T-large gates follow `routes/bug-refactor.md` ("T-large refactor lane gates") and the lane skills `osp-refactor`, `osp-doc-review`, `osp-propagate`, and `osp-integrated-acceptance` (baseline mode). Review, commit, merge+accept, and done gates follow the Bug review matrix in `../osp-workflow/review.md` and the shared gates in `../osp-workflow/protocol.md`; the worker lead never signs the evidence gate.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/bug-agile.md` | T-small or T-medium lane |
| `routes/bug-refactor.md` | T-large lane and "T-large refactor lane gates" |
| `../osp-bug-framing/SKILL.md` | Bug framing method |
| `../osp-build/references/tdd.md` | RED/GREEN method |
| `../osp-refactor/SKILL.md` | T-large refactor brief and behavior baseline method |
| `../osp-problem-definition/SKILL.md` | expectation contested or scope ambiguous |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Entry gate: a recorded failure signature is required; no signature means it is not a Bug.
- RED, root-cause, GREEN, and T-large baseline/target/integrated-acceptance gates as in Procedure.
- Review and commit: the Bug review matrix in `../osp-workflow/review.md`; the worker lead never signs the reviewer's evidence and commits the batch only after the verdict.

## Stop

- No Bug without a recorded failure signature.
- No product feature work; use `osp-feature`.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance.
- Never self-accept.
