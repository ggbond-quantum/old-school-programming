# OSP review contract (shared contract)

> Shared contract, not a skill. Owns the per-type review matrices, review
> timing and depth, severity and response, and the reviewer's gate artifacts.
> Split from `protocol.md`
> ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).
> Review lenses and depth detail: `skills/osp-code-review/SKILL.md`; the
> review-response protocol: `skills/osp-receive-review/SKILL.md`.

## Review matrix (Feature)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | No review | Client request | Route lead signs the evidence gate (reversible only; the router signs after the worker lead's evidence report) |
| T-medium | Worker-lead judgment | Code crosses >1 module or changes a public interface | Route lead signs (reversible only; same rule) |
| T-large | Review | Every structural batch + every behavior ticket; every ADR/change TRD via `osp-doc-review` when those documents exist; SAD-vs-decision consistency when the project uses a SAD | Never skipped |

- The client may request a review at any time; the route lead dispatches the
  reviewer and records the verdict.
- Reviewer scope: code and documents. Give mandatory attention to module
  coupling and data pipelines only when the change touches modules, public
  interfaces, or data flow. The reviewer does not edit code; findings return to
  the producing role, then are re-checked.
- The verdict lives in the Spec's `## Review` section and the reviewer's
  worklog. A separate report is created only when the client asks or the
  findings are too large to read in the Spec section.
- The route lead's evidence sign-off is recorded in the SAD runtime view when
  the project has one, otherwise in the worklog; one-way doors and T-large never
  skip review.

## Review matrix (Bug)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always; deep code review when cross-module, public interface, security, or data loss | Never skipped |
| T-large | Reviewer evidence check + design review | Always; every structural batch, every fix ticket, and every ADR/change TRD via `osp-doc-review` when those documents exist; SAD-vs-decision consistency when the project uses a SAD | Never skipped |

- The evidence check verifies RED failed before, GREEN passes, the regression
  test exercises the root cause, and the diff contains only root-cause files,
  the test, and necessary writeback.
- The worker lead never signs the Bug evidence gate.

## Review matrix (Experiment)

| Tier | Default | Mandatory | If skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always | Never skipped |
| T-large | Reviewer evidence check plus a protocol design review before the run | Always | Never skipped |

- The evidence check verifies the frozen pre-registration commit, instrument
  RED/GREEN, candidate sanity, a reproducible run record, analysis adherence,
  no cherry-picked runs, and no product code.
- The worker lead never signs the Experiment evidence gate. Deep code review is
  not part of the route; promoting an instrument to the product test suite
  creates a Feature child.

## Review timing and depth

Review depth is `quick` after a green slice and `thorough` before merge; the lens
sets and the cross-module, public-interface, security, data-loss, and T-large
mandates are owned by `skills/osp-code-review/SKILL.md` ("Depth and timing").
`osp-doc-review` runs before the target decision and again after propagation,
checking the durable documents in scope; when the project uses SAD/ADR, it also
checks the SAD against the latest accepted decision and the ADR plain-language
summary. Never gate on a red tree; T-large batch details live in the refactor
lane routes.

## Severity and response

| Severity | Meaning | Gate |
|---|---|---|
| Blocker | Correctness, security, data loss, public-interface break, missing verification, one-way-door violation | Blocks merge and acceptance |
| High | Module boundary/coupling violation, data-flow error, missing required Spec behavior, critical test gap | Blocks acceptance |
| Medium | Maintainability, edge case, performance risk, convention violation | Fix or defer with an owner |
| Low | Naming, style, minor duplication, optional improvement | Record or defer |

`false` / `maybe-false` are verification conclusions, not severities. The
producing role follows `osp-receive-review`; the reviewer does not edit code.
No open Blocker/High at merge; no open High at acceptance; every Medium is fixed
or deferred with an owner.

## Reviewer artifacts

Reviewer conclusions record the verdict and scope in the reviewer's worklog
through `scripts/osp_events.py` (single writer — no manual JSON append);
gate artifacts are cited in the commit request evidence (`delivery-git.md`).