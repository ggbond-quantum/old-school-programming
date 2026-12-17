# OSP Implement Refactor — structure without behavior change

Consumer mode of the `osp-build` TDD loop for the structural batches of the
T-large refactor lane (`../../osp-refactor/references/tlarge-lane.md`, stage 8;
Feature and Bug deltas in `../../osp-feature/routes/feature-refactor.md` and
`../../osp-bug/routes/bug-refactor.md`). A standalone refactor is absorbed by
that lane. Stage facts live in the lane files; this reference owns only the
engine-side steps. Test quality: `tdd.md`.

## Expectation source

The recorded `## Behavior baseline` in the item Spec
(`../../osp-integrated-acceptance/references/baseline.md`) plus the
`## Refactor brief` expand/migrate/contract batch plan. **Red is skipped**:
the baseline replaces it — existing behavior must keep passing, not newly
fail. A Bug baseline marks the known defect path as the allowed exception.

## Steps

1. **Verify the baseline before the first edit**: run the recorded
   `## Behavior baseline` and show it green (Bug: green except the marked
   defect path). No structural edit before this run.
2. **One batch at a time**: follow the item Spec's expand -> migrate ->
   contract plan on the one item branch. Each batch is structure-only: no
   public behavior change, no defect fix, no new dependency.
3. **Move tests, not assertions**: tests may move to the new seam;
   public-behavior assertions must not change. If one must change, stop and
   re-triage to Feature — the work is not a refactor.
4. **Baseline after every batch**: run the baseline after each batch; a batch
   that breaks it is not done — fix or revert the batch before continuing.
5. **Behavior lands last**: the final behavior/fix tickets are separate
   tickets running `implement-feature.md` (Feature RED -> GREEN) or
   `implement-bug.md` (Bug RED -> root cause -> fix -> GREEN); no structural
   batch smuggles behavior in.

## Boundaries

- No RED for new behavior in this mode; no behavior change in any batch.
- No child Ks, no per-batch merge; the lane owns the branch and merge rules.

## Done and evidence

- Baseline run before the first edit and after every batch; batch list labeled
  expand/migrate/contract; public-behavior assertions unchanged; behavior/fix
  evidence comes from the final tickets, not the batches.