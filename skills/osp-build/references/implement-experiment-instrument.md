# OSP Implement Experiment Instrument — measurement, not product

Consumer mode of the `osp-build` TDD loop for Experiment instrumentation:
`../../osp-experiment/routes/experiment-diagnostic.md` (stage 4) and
`../../osp-experiment/routes/experiment-validation.md` (stage 5). It builds
the detector/capture harness or run instrument — never product code. Stage
facts live in those lane files; this reference owns only the engine-side
steps. Test quality: `tdd.md`.

## Expectation source

The committed, pre-registered protocol: the diagnostic N-run plan (failure
signature, conditions, stopping rule) or the validation pre-registration
(`templates/spec/experiment-spec.md`, `frozen_at: <commit>`). There is no
Feature Spec and no product criterion; the protocol defines what the
instrument must detect or measure.

## Steps

1. **Read the committed protocol**: instrument scope is exactly what the
   protocol needs to measure. The protocol approval (PM/client per the lane)
   covers seam confirmation — the measurement interfaces are the seams; the
   implement stage adds no client touch.
2. **Red — known-answer test**: write a test that seeds a known failure (or a
   known input with a worked-out expected measurement) and requires the
   instrument to detect/report it. Show it red against the unbuilt or naive
   instrument. Include the negative control: a clean run must not trigger
   detection — an always-firing detector is a broken instrument.
3. **Green — only enough instrument**: build the minimum detector/harness
   that passes the known-answer test and the negative control.
4. **Determinism check**: repeat the run with the same seed and environment;
   the signature/measurements must be identical. A non-deterministic
   instrument stops here and gets fixed before any real run.
5. **Candidate sanity (validation only)**: run the protocol's sanity check on
   the candidate. A failed sanity check is an implementation bug, not
   evidence against the hypothesis — fix the instrument; the run does not
   count.
6. **Stop before the experiment**: running, measuring, and analyzing are
   later lane stages, not part of this loop.

## Boundaries

- No product code: the detector, harness, and scripts live in
  `experiments/K<n>-<slug>/`; the product build and dependency manifests are
  unchanged.
- No protocol edits: a needed protocol change is a new Experiment child per
  the lane rules.

## Done and evidence

- Known-answer red/green output, negative-control result, determinism check
  output, (validation) candidate sanity result, and all files confined to
  `experiments/K<n>-<slug>/`.