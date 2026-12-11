---
name: osp-feature
description: '[Requirements & product] Run a Feature work item: a new or changed product behavior. Use when the client asks to add, build, change, or improve a capability, flow, or user-visible behavior. Not for a broken existing behavior (use osp-bug), a hypothesis (osp-experiment), a standalone architecture decision (osp-architecture), or algorithm formalization (osp-algorithm).'
---

# OSP Feature

## Overview

Feature is the delivery workflow for new or changed product behavior. It is one
of the seven type workflows; the shared contracts live in
`../osp-workflow/protocol.md`, and `osp-triage` owns the type/size/router
record.

The Feature workflow owns its two lanes:

- `routes/feature-agile.md` — T-small and T-medium;
- `routes/feature-architecture.md` — T-large.

## First step

Run `/osp-triage` to record type `feature`, family, size, decision class,
attention budget, links, and capabilities, and to create `K<n>`. Then use the
size rubric in `../osp-triage/triage.md` and choose the lane.

## Size route

| Size | Lane | Notes |
|---|---|---|
| T-small | `routes/feature-agile.md` | PM and architect compressed or skipped |
| T-medium | `routes/feature-agile.md` | Full PM -> architecture -> engineer chain |
| T-large | `routes/feature-architecture.md` | Parent Feature + `osp-architecture-scan` + `osp-doc-review` + `osp-decompose` + `osp-propagate` + `osp-integrated-acceptance` + child Features |

A T-large Feature keeps the Feature type; it does not switch to
`osp-architecture`. The architecture lane calls the architecture design skills
internally. Its evidence chain is `osp-architecture-scan` -> `osp-doc-review` ->
client decision -> `osp-decompose` -> child delivery in `osp-build` /
`osp-implement-spec` parent-branch mode -> `osp-propagate` ->
`osp-doc-review` -> `osp-integrated-acceptance`. Child Features are
T-small/T-medium only; one parent branch; one merge.

## Experiment spike

A Feature spike creates a validation Experiment child (`osp-experiment`,
`--parent K<feature>`, `blocked_by` the spike decision). The Feature's framing
covers the spike question; the result returns to the Feature's decision, and a
scope change follows the Feature's size/architecture path.

## Shared gates

- `../osp-workflow/protocol.md` — commit requests, worklog timing, review
  matrix, merge/accept, stage handoff.
- `../osp-triage/triage.md` — the five-signal size rubric and re-grade rules.
- The route file's stage table defines the order; the shared protocol defines
  the gates.

## Boundaries

- No product decision without the client's framing/acceptance gate.
- No standalone architecture decision; use `osp-architecture` for that type.
- No bug repro workflow; use `osp-bug` when existing behavior is wrong.
- No behavior-preserving refactor; use `osp-refactor`.
- No direct execution; the route dispatches to the specialist roles.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
