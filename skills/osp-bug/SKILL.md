---
name: osp-bug
description: '[Testing & quality] Run a Bug work item: frame a reported defect (observed vs expected, expectation source, impact, acceptance, severity), then reproduce and fix an existing behavior that is wrong. Use when the client reports a defect, regression, crash, incorrect result, or asks to frame a defect. Not for new or changed behavior (use osp-feature), a hypothesis (osp-experiment), or a standalone architecture decision (osp-architecture).'
---

# OSP Bug

## Overview

Bug is the delivery/evidence workflow for an existing behavior that is wrong. It
is one of the seven type workflows; the shared contracts live in
`../osp-workflow/protocol.md`, and `osp-triage` owns the type/size routing
record. The Bug lifecycle is
intake → framing → RED (reproduce) → fix → GREEN (regression) → review →
accept → writeback → close.

## First step

Run `/osp-triage` to record type `bug`, severity (P0/P1/P2), family, size,
decision class, attention budget, links, capabilities, and `--parent` when the
item is a child; create `K<n>` and move it to `doing`. Then use the Bug rubric in
`../osp-triage/triage.md` and choose the lane.

## Size route

| Size | Lane | Notes |
|---|---|---|
| T-small | `routes/bug-agile.md` | `.osp/plan.md` is the primary document; client confirmation is batched |
| T-medium | `routes/bug-agile.md` | Bug Spec from `templates/spec/bug-spec.md`; one framing confirmation |
| T-large | `routes/bug-architecture.md` | `osp-bug-framing`, `osp-architecture-scan` impact/full, `osp-baseline`, `osp-doc-review`, `osp-decompose`, `osp-propagate`, `osp-integrated-acceptance`, child Bugs |

A T-large Bug keeps the Bug type; it does not switch to `osp-architecture`. Its
evidence chain is `osp-bug-framing` -> impact scan -> `osp-baseline` record ->
full scan -> architecture design -> `osp-doc-review` -> client decision ->
`osp-decompose` -> child delivery in parent-branch mode with baseline `verify`
-> `osp-propagate` -> `osp-doc-review` -> `osp-integrated-acceptance`.

## Contract

- **Repro is a precondition.** A recorded failure signature is required: a
  failing test where a test surface exists, otherwise a deterministic
  reproduction script with captured output. An intermittent failure needs an
  N-run signature or instrumentation evidence. A Bug with no recorded signature
  at all is not a Bug; return to problem definition or triage it as a Feature.
- **Primary document.** T-medium/T-large use a Spec at
  `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`; T-small uses
  `.osp/plan.md` and records the RED evidence and a one-line root cause.
- **Smallest fix.** Fix the defect, not the surrounding design. No drive-by
  refactors, no new dependencies without approval. The fix touches only the
  root-cause files, the regression test, and necessary writeback.
- **Root cause before GREEN.** Record the `file:line` causal chain and why the
  existing tests missed it before the regression passes.
- **Regression stays.** The failing test or minimal repro becomes the permanent
  regression proof; do not delete or quarantine it to make the suite green.
- **Non-deterministic → diagnostic Experiment child.** Create a diagnostic
  Experiment child (`osp-experiment`, `--parent K<bug>`, `blocked_by` the Bug),
  capped at T-medium; a T-large diagnosis re-grades the Bug to its architecture
  lane. The Bug stays `blocked` with the wake condition "Experiment returns a
  cause or a deterministic signature", then resumes RED.
- **Scope change → Feature child.** If the fix changes behavior beyond the
  defect, create a Feature child (`--parent K<bug>`, `blocked_by` the
  scope-change framing decision). The Bug type never changes in place; the Bug
  stays `blocked` with the wake condition "Feature child accepted" and closes
  after that child.
- **Review.** Every tier gets a reviewer evidence check (RED failed before,
  GREEN passes, the test exercises the root cause, no unrelated files). Deep
  code review is mandatory only for cross-module, public-interface, security, or
  data-loss changes. The worker lead never signs the Bug evidence gate.
- **Shared gates.** `../osp-workflow/protocol.md` — commit requests, worklog,
  review, branch, merge, accept, and stage handoff.

## Acceptance

- Reviewer evidence: RED reproduction, GREEN regression, root cause, and no
  unrelated changes.
- Client value: the observed behavior is fixed; T-small may be batch-confirmed.
- T-large also requires the mainline baseline to stay green and an integrated
  acceptance of the parent.

## Detailed route

- `routes/bug-agile.md` — T-small and T-medium stage tables and route checklist.
- `routes/bug-architecture.md` — T-large impact, baseline, scan, decision,
  decomposition, and integrated acceptance.
- Shared protocol: `../osp-workflow/protocol.md`.
- Attention tickets and checkpoints: `/osp-attention`.

## Boundaries

- No Bug without a recorded failure signature.
- No product feature work; use `osp-feature`.
- No drive-by refactor; use `osp-refactor`.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| bug-framing | `references/osp-bug-framing.md` | `osp-bug-framing` |
