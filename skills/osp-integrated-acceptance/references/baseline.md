# OSP Integrated Acceptance — Baseline

## Purpose

Define and verify the evidence a change must not break:

- **Bug mode** — T-large Bug trunk contract: build, entry-point smoke checks,
  core data-pipeline golden path.
- **Refactor mode** — T-large structural behavior baseline: public behavior
  contract, full suite, characterization tests, golden paths.

## When / When not

T-large Feature/Bug `record` before the first structural change; `verify`
after every structural batch and at integrated acceptance. Bug lanes mark the
known defect path. Not for T-small/T-medium work, suite redesigns, or behavior
changes.

## Inputs

The parent Bug Spec and impact scan, or the T-large parent Spec and behavior
contract; README, manifests, CI config, board row, documented verification
commands.

## Procedure

1. Discover build, test, and entry-point commands from documented sources;
   never invent commands.
2. **Bug mode:** identify smoke checks and the core golden path from the
   impact scan.
3. **Refactor mode:** identify the public behavior contract (interfaces,
   persisted formats, CLI/API responses, observable side effects); run the
   full suite; add characterization tests where coverage is missing.
   Temporary internal probes keep their evidence in the Spec.
4. `record`: write exact commands, expected results, observed result, commit,
   and timestamp into `## Mainline baseline` (Bug) or `## Behavior baseline`
   (refactor).
5. Run the baseline once; if already red, record the failure and apply the
   failure rules — never a false green.
6. `verify`: run the exact recorded commands, compare, append the result with
   commit and timestamp; a batch that breaks the baseline is not done.
7. Tests may move to a new seam; public-behavior assertions must not change —
   an assertion that must change means the behavior changed: stop, re-triage.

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

The baseline section in the parent Spec (`## Mainline baseline` for Bug,
`## Behavior baseline` for T-large); verify results in the parent Spec and
worklog.

## Gates

- Recorded commands and expected results pass before target design; the
  baseline stays green after every structural batch and at acceptance.
- P0 containment is the only Bug exception, recorded and counted in the
  budget; a T-large structural lane has no red-baseline exception.

## Failure and stop rules

- An undiscoverable command is an open question for the worker lead, not a
  guess.
- A Bug baseline that cannot pass blocks design unless P0 containment applies;
  a red structural baseline blocks batches until a Bug fix restores green.
- No reliable behavior signal or feasible characterization test blocks the
  structural batches.
- A flaky check is recorded as flaky with its run count, never dropped.

## Done and evidence

The command/behavior table with expected/observed results, commit, timestamp,
and pass/fail per run.

## Boundaries

- No new test framework, behavior change, or broad refactor inside the
  baseline; it records and verifies. No false green.