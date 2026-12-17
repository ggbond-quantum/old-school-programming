# OSP Implement Bug — restore existing behavior

Consumer mode of the `osp-build` TDD loop for Bug work: the agile lane
(`../../osp-bug/routes/bug-agile.md`, stage 3, T-small/T-medium) and the fix
tickets of the T-large refactor lane (`../../osp-bug/routes/bug-refactor.md`;
`../../osp-refactor/references/tlarge-lane.md`, stage 9). Stage facts live in
those lane files; this reference owns only the engine-side steps. Test
quality: `tdd.md`.

## Expectation source

The **existing** behavior contract — PRD, TRD, prior Specs, or interface
contracts — as recorded by `../../osp-bug-framing/SKILL.md`. A Bug invents no
new expectation. T-small has no Spec: `.osp/plan.md` carries observed/expected
behavior, the RED plan, and acceptance. T-medium/T-large use the Bug Spec from
`templates/spec/bug-spec.md`.

## Steps

1. **Confirm the framing record**: the expectation source and the seam list
   were confirmed at the framing stage (stage 2); that confirmation replaces
   the per-test client check in `tdd.md` — the implement stage adds no client
   touch. If either is missing, return to framing.
2. **Red — reproduce the recorded signature**: a failing test at the confirmed
   seam, or a deterministic script with captured output. The failure must
   match the recorded failure signature, not a different error. An
   intermittent failure stops this mode and creates a diagnostic Experiment
   child per the lane rules; never retry until green-looking.
3. **Root cause before GREEN**: investigate and write the root cause into
   `.osp/plan.md` (`file:line`, causal chain) before any fix. No fix code
   while the root cause is unrecorded.
4. **Green — smallest fix**: change only the root-cause files, add the
   regression test, and do the necessary writeback. An adjacent defect or a
   refactor temptation leaves this mode per the lane's fix-scope rules.
5. **Keep the regression**: the reproducing test stays as a permanent
   regression test; run it plus the full suite. In the T-large lane the
   baseline runs with the fix (the marked defect path turns green).

## Boundaries

- No new behavior: a scope change becomes a Feature child per the lane rules.
- No fix without recorded Red evidence and root cause.

## Done and evidence

- Red reproduction output matching the signature, the root-cause record,
  green regression plus full suite, and a diff confined to the fix scope.