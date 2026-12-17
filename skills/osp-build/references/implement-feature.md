# OSP Implement Feature — new capability

Consumer mode of the `osp-build` TDD loop for Feature work: the agile lanes
(`../../osp-feature/routes/feature-agile.md`, T-small/T-medium) and the final
behavior tickets of the T-large refactor lane
(`../../osp-refactor/references/tlarge-lane.md`, stage 9). Stage facts (gates,
human budget, routing) live in those lane files; this reference owns only the
engine-side steps. Test quality: `tdd.md`.

## Expectation source

The Feature Spec (`docs/specs/<date>-<slug>.md`) is the sole source of the
expected behavior, including its `## UI design` section when UI-bearing. The
capability does not exist yet — Red means **absence**, not breakage.

## Steps

1. **Confirm seams at framing**: the seam list is confirmed with the client
   during the framing gate (`osp-problem-definition`); record it in
   `.osp/plan.md` before the first test. The implement stage itself adds no
   client touch.
2. **Red — the capability is absent**: write one failing test at a confirmed
   seam for a behavior the Spec requires. Show the red output and check it
   fails for the right reason: the expected behavior is missing (assertion
   failure or missing symbol), not an environment, setup, or unrelated error.
3. **Green — only enough new code**: implement the minimum that passes the
   test; no extras, no drive-by cleanup, no behavior beyond the Spec.
4. **Show and map**: show the green run; map the cycle to its Spec criterion.
   A criterion stays open until red and green are shown. One seam, one test,
   one minimal implementation per cycle; repeat per vertical slice.
5. **Verify and close**: criterion-to-evidence table, full suite, review, and
   close-out follow `../SKILL.md` steps 8–10 unchanged.

## Boundaries

- A missing or ambiguous expectation returns to the PM (framing), never
  invention by the engineer.
- No refactoring while red; structural work belongs to the refactor lane
  (`implement-refactor.md`).

## Done and evidence

- Red output showing the absent behavior, green runs, seam list,
  criterion-to-evidence table; UI-bearing work includes the `## UI design`
  revert paths and budgets with evidence.