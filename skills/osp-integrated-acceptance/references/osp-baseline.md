---
name: osp-baseline
description: 'Record and verify a mainline baseline for a T-large Bug or a behavior baseline for a T-large structural change: build, entry smoke, golden path, full suite, and characterization tests. Not for Feature acceptance, broad test redesign, or code changes.'
---

# OSP Baseline

## Purpose

Define and verify the evidence that a change must not break:

- **Bug mode** — the minimal trunk contract for a T-large Bug: build, critical
  entry-point smoke checks, and the core data-pipeline golden path.
- **Refactor mode** — the behavior baseline for a T-large structural change:
  the public behavior contract, the full suite, characterization tests, and the
  golden paths.

## When / When not

Use for:

- T-large Feature/Bug `record`, before the first structural change;
- T-large Feature/Bug `verify`, after every structural batch and at integrated
  acceptance;
- T-large Bug lanes mark the known defect path in the baseline.

Do not use for a T-small/T-medium Feature or Bug, a broad test-suite redesign,
or a product behavior change.

## Inputs

- The parent Bug Spec and impact scan, or the T-large parent Spec and its
  behavior contract.
- README, manifests, CI config, and the board row.
- The project's documented verification commands.

## Procedure

1. Discover the build, test, and critical entry-point commands from the
   documented sources. Do not invent commands.
2. **Bug mode:** identify the critical entry-point smoke checks and the core
   data-pipeline golden path from the impact scan.
3. **Refactor mode:** identify the public behavior contract (interfaces,
   persisted formats, CLI/API responses, observable side effects); run the full
   suite; add public-behavior characterization tests where coverage is missing.
   Internal probes may be temporary, but their evidence stays in the Spec.
4. `record`: write the exact commands, expected results, current observed
   result, commit, and timestamp into `## Mainline baseline` (Bug) or
   `## Behavior baseline` (refactor).
5. Run the baseline once. If it is already red, record the failure. For a Bug,
   the P0 containment option applies; for a T-large structural change, a red
   baseline blocks the structural batches and is fixed through a Bug first.
   Never record a false green.
6. `verify`: run the exact recorded commands, compare the results, and append
   the result with commit and timestamp. A batch that breaks the baseline is not
   done.
7. Tests may move to a new seam, but assertions about public behavior must not
   change. If an assertion must change, the behavior changed: stop and
   re-triage.

## Output shape

```markdown
## Mainline baseline

| Check | Command | Expected | Observed | Commit | Result |
|---|---|---|---|---|---|
```

```markdown
## Behavior baseline

| Behavior | Test/command | Expected | Before | After | Result |
|---|---|---|---|---|---|
```

## Outputs

- `## Mainline baseline` in the parent Bug Spec, or `## Behavior baseline` in
  the T-large parent Spec.
- Verify results in the parent Spec and the worklog.

## Gates

- The baseline gate: commands and expected results exist and pass before
  target design.
- The verify gate: the baseline stays green after every structural batch and at
  integrated acceptance.
- P0 containment is the only Bug exception; it is recorded and counted in the
  budget. A T-large structural lane has no red-baseline exception.

## Failure and stop rules

- A command that cannot be discovered is an open question for the worker lead,
  not a guess.
- A Bug baseline that cannot pass blocks design unless the P0 containment
  exception applies.
- A red structural baseline blocks the structural batches until a Bug fix
  restores green.
- No reliable behavior signal and no feasible characterization test blocks the
  structural batches.
- A flaky check is recorded as flaky with its observed run count; it is not
  silently dropped.

## Done and evidence

Show the command/behavior table, expected/observed results, commit, timestamp,
and pass/fail for every run.

## Boundaries

- No new test framework or product behavior change.
- No broad refactor inside the baseline; it records and verifies.
- No false green.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.
