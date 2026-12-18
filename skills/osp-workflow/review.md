# OSP review contract (shared contract)

> Shared contract, not a skill: per-type review matrices, timing, severity
> and response, reviewer gate artifacts. Lenses/depth:
> `skills/osp-code-review/SKILL.md`; response protocol:
> `skills/osp-receive-review/SKILL.md`.

## Review matrix (Feature)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | No review | Client request | Route lead signs the evidence gate (reversible only; router signs after the worker lead's report) |
| T-medium | Worker-lead judgment | Code crosses >1 module or changes a public interface | Route lead signs (reversible only; same rule) |
| T-large | Review | Every structural batch and behavior ticket; ADR/change TRD via `osp-doc-review` when present; SAD-vs-decision consistency when a SAD exists | Never skipped |

- The client may request a review anytime; the route lead dispatches and
  records the verdict. Scope: code and documents; module coupling and data
  pipelines get mandatory attention on interface/data-flow changes. The
  reviewer never edits; findings return to the producer and are re-checked.
  For a UI-bearing Feature, review also checks the Spec `## UI design` against
  the implementation: screens and states, revert paths, accessibility,
  engine/asset budgets, and the named UI acceptance evidence.
- The verdict lives in the Spec's `## Review` section and the reviewer's
  worklog; a separate report only on request or when findings outgrow it.
  Evidence sign-off: SAD runtime view if present, else the worklog; one-way
  doors and T-large never skip review.

## Review matrix (Bug)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always; deep code review when cross-module, public interface, security, or data loss | Never skipped |
| T-large | Reviewer evidence check + design review | Always; every structural batch and fix ticket; ADR/change TRD via `osp-doc-review` when present; SAD-vs-decision consistency when a SAD exists | Never skipped |

- The evidence check verifies RED failed before, GREEN passes, the regression
  test exercises the root cause, and the diff contains only root-cause files,
  the test, and necessary writeback. The worker lead never signs the Bug
  evidence gate.

## Review matrix (Experiment)

| Tier | Default | Mandatory | If skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always | Never skipped |
| T-large | Reviewer evidence check plus a protocol design review before the run | Always | Never skipped |

- The evidence check verifies the frozen pre-registration commit, instrument
  RED/GREEN, candidate sanity, a reproducible run record, analysis adherence,
  no cherry-picked runs, and no product code. The worker lead never signs the
  Experiment evidence gate. Deep code review is outside the route; promoting
  an instrument to the product test suite opens a Feature child.

## Review timing and depth

Code-review depth, timing, lenses, and mandates: the depth table in
`skills/osp-code-review/SKILL.md`. `osp-doc-review` runs before the target
decision and after propagation; with SAD/ADR it checks the SAD against the
latest accepted decision and the ADR summary. Never gate on a red tree;
T-large batch details: the refactor lane routes.

## Severity and response

| Severity | Meaning | Gate |
|---|---|---|
| Blocker | Correctness, security, data loss, public-interface break, missing verification, one-way-door violation | Blocks merge and acceptance |
| High | Module boundary/coupling violation, data-flow error, missing required Spec behavior, critical test gap | Blocks acceptance |
| Medium | Maintainability, edge case, performance risk, convention violation | Fix or defer with an owner |
| Low | Naming, style, minor duplication, optional improvement | Record or defer |

`false` / `maybe-false` are verification conclusions, not severities. The
producing role follows `osp-receive-review`. No open Blocker/High at merge;
no open High at acceptance; every Medium is fixed or deferred with an owner.
No finding is silently dropped: every finding ends fixed, deferred with an
owner, rejected with a recorded reason, or escalated — in the reviewer's
`Rejected` appendix and the producer's response alike.

## Reviewer artifacts

Verdict and scope go to the reviewer's worklog via `scripts/osp_events.py`
(single writer); gate artifacts are cited in the commit request evidence
(`delivery-git.md`).