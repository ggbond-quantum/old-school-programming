---
name: osp-baseline
description: 'Record and verify the minimal mainline baseline for a T-large Bug: build, critical entry smoke, and core pipeline golden path. Not for Feature acceptance, broad test redesign, or code changes.'
---

# OSP Baseline

## Purpose

Define and verify the **minimal trunk contract** for a T-large Bug: the build,
the critical entry-point smoke checks, and the core data-pipeline golden path.
The baseline proves that a fix did not break the trunk.

## When / When not

Use for:

- Bug T-large `record`, after the impact analysis and before the full scan;
- Bug T-large `verify`, after every child delivery and at integrated
  acceptance.

Do not use for a Feature, a T-small/T-medium Bug, a broad test-suite redesign,
or a product behavior change.

## Inputs

- The parent Bug Spec.
- The impact scan's golden paths.
- README, manifests, CI config, and the board row.
- The project's documented verification commands.

## Procedure

1. Discover the build, test, and critical entry-point commands from the
   documented sources. Do not invent commands.
2. Identify the critical entry-point smoke checks and the core data-pipeline
   golden path from the impact scan.
3. `record`: write the exact commands, expected results, current observed
   result, commit, and timestamp into `## Mainline baseline` in the parent Bug
   Spec.
4. Run the baseline once. If it is already red, record the failure and the P0
   containment option. Never record a false green.
5. `verify`: run the exact recorded commands, compare the results, and append
   the result with commit and timestamp. A child that breaks the baseline is
   not done.

## Output shape

```markdown
## Mainline baseline

| Check | Command | Expected | Observed | Commit | Result |
|---|---|---|---|---|---|
```

## Outputs

- `## Mainline baseline` in the parent Bug Spec.
- Verify results in the parent Spec and the worklog.

## Gates

- The baseline gate: commands and expected results exist and pass before
  architecture design.
- The verify gate: the baseline stays green after every child and at
  integrated acceptance.
- P0 containment is the only exception; it is recorded and counted in the
  budget.

## Failure and stop rules

- A command that cannot be discovered is an open question for the AM, not a
  guess.
- A baseline that cannot pass blocks design unless the P0 containment
  exception applies.
- A flaky check is recorded as flaky with its observed run count; it is not
  silently dropped.

## Done and evidence

Show the command table, expected/observed results, commit, timestamp, and
pass/fail for every run.

## Boundaries

- No new test framework or product behavior change.
- No broad refactor and no false green.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.
