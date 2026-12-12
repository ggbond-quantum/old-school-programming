# OSP Refactor Method

## Purpose

Provide the behavior-preserving method used inside a T-large Feature or Bug
lane. It is a method, not a work type: there is no standalone refactor item and
no `refactor` board type.

## When / When not

Use inside `feature-refactor.md` and `bug-refactor.md` for the structural
batches of a T-large change.

Do not use for a T-small/T-medium Feature or Bug, a standalone refactor request,
or a behavior change that is not part of a T-large lane.

## Inputs

- The parent Spec and its behavior contract.
- The scan artifact and the target design (ADR, SAD/change-TRD deltas).
- The current branch and the project verification commands.

## Method

1. Record the Behavior baseline with `osp-baseline` mode `refactor` before the
   first structural change. A red baseline blocks the structural batches; a Bug
   lane marks the known defect path.
2. Design the target and the batch plan: the target module/seam, the deletion
   test, and the expand -> migrate -> contract order. A one-way target gets an
   ADR and the client decision.
3. Execute one structural batch at a time on the parent branch. Keep public
   behavior and public assertions unchanged; tests may move to a new seam.
4. Keep the Feature behavior change or the Bug fix out of the structural
   batches. It is the final batch and uses the normal RED/GREEN review.
5. Verify the baseline after every batch and at acceptance. A behavior change
   found inside a structural batch is a scope failure, not a refactor.

## Gates

- Baseline gate: the behavior baseline is recorded and green before the first
  structural change.
- Target gate: the target and batch plan exist before execution; a one-way
  target has its ADR and client decision.
- Batch gate: every batch is behavior-preserving and keeps the baseline green.
- Review gate: `osp-code-review` refactor lens for the structural batches; the
  final behavior/fix batch gets the normal full review.
- Acceptance gate: baseline verify plus the structure goal; the final behavior
  or fix evidence is separate.

## Boundaries

- No standalone refactor type, branch, or merge.
- No behavior change inside a structural batch.
- No child Ks; one parent Spec and one parent branch.
- No new dependency or drive-by fix inside a structural batch.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.

## References

- Feature lane: `../osp-feature/routes/feature-refactor.md`
- Bug lane: `../osp-bug/routes/bug-refactor.md`
- Baseline: `../osp-integrated-acceptance/references/osp-baseline.md`
- Code review: `../osp-code-review/SKILL.md`
