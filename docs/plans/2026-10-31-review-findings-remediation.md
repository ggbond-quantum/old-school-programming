# Plan: Review findings remediation

- Date: 2026-10-31
- Status: active
- Related: docs/specs/2026-10-31-review-findings-remediation.md

## Goal

Resolve the 48 reviewed defects in priority order with one verified, independently committable change per finding and no loss of unrelated work or user data.

## Scope

- In: finding-1 through finding-48 from review-e4fc9f8c-67d5-4b47-bb9b-e24d12dc6bc2 and their targeted tests/docs.
- Out: new features, unrelated refactors, dependency installation without need, unrelated uncommitted files, and historical code no longer present.

## Steps

1. Bootstrap state, capabilities, role server, and engineer/reviewer run — evidence: active Spec, K20 doing, zero sync errors.
2. Fix F01/F13/F14 first — evidence: one RED→GREEN test and one gated commit per P0 finding.
3. Fix the 32 P1 findings in report order — evidence: targeted test/repro, scoped diff, approved commit, and work log per finding.
4. Fix the 13 P2 findings in report order — evidence: targeted test/repro, scoped diff, approved commit, and work log per finding.
5. Run relevant aggregate suites and reviewer write-back — evidence: recorded command results, ADR/docs updates, checked Spec/plan, completed run, K20 done.

## Completion criteria

- [ ] Every P0 finding is fixed or documented as no longer applicable.
- [ ] Every P1 finding is fixed or documented as no longer applicable.
- [ ] Every P2 finding is fixed or documented as no longer applicable.
- [ ] All changes preserve unrelated work and satisfy the one-finding-per-commit rule.
- [ ] Reviewer write-back and aggregate verification are complete.

## Risks

- Commit-gate defects affect the workflow itself → prioritize F01–F04 and inspect every requested diff before approval.
- Installer cleanup can destroy user data → test managed manifests and preservation boundaries before deletion.
- Shared files contain multiple findings → keep each commit hunks/tests scoped to one finding even when the path repeats.
- Existing environment may lack test dependencies → record exact unverified cases; do not claim green suites.

## Refs

- Spec: docs/specs/2026-10-31-review-findings-remediation.md
- Review: review-e4fc9f8c-67d5-4b47-bb9b-e24d12dc6bc2
