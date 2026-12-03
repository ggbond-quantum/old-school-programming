---
name: osp-bug
description: 'Run a Bug work item: an existing behavior is wrong and a reproducible failure exists. Use when the client reports a defect, regression, crash, or incorrect result. Not for new or changed behavior (use osp-feature), a hypothesis (osp-experiment), or a standalone architecture decision (osp-architecture).'
---

# OSP Bug

## Status

**Interface only.** This skill defines the Bug workflow contract. The detailed
stage table, role handoffs, and acceptance matrix are owned by a separate
session; do not treat this file as the full Bug route.

## First step

Run `/osp-triage` to record type `bug`, family, size, decision class, attention
budget, links, and capabilities, and to create `K<n>`.

## Contract

- **Repro is a precondition.** A Bug without a reproducible failure is not a
  Bug; return to triage or the problem-definition stage.
- **Primary document.** A Spec at `docs/specs/<date>-<slug>.md` (T-small may use
  `.osp/plan.md` until the Spec exists).
- **Smallest fix.** Fix the defect, not the surrounding design. No drive-by
  refactors, no new dependencies without approval.
- **Regression test.** The failing test or minimal repro is written before the
  fix and stays as the regression proof.
- **Non-deterministic → Experiment.** A flaky, race, or intermittent failure
  creates an Experiment child (`--parent K<bug>`, `blocked_by` the Bug); the Bug
  parent stays blocked until the experiment returns a cause.
- **Scope change → Feature.** If the fix changes behavior beyond the defect,
  re-triage as a Feature.
- **Shared gates.** `../osp-workflow/protocol.md` — commit requests, worklog,
  review, merge, accept, stage handoff.

## Detailed route

The detailed stage table is intentionally not in this file. The separate Bug
design session owns:

- the reproduce → root cause → fix → regression → review → merge/accept stages;
- the role handoffs and evidence requirements;
- the Bug acceptance matrix.

Until then, use the shared stages in `../osp-workflow/SKILL.md` and the contract
above.

## Boundaries

- No Bug without a repro.
- No product feature work; use `osp-feature`.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
