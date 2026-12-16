---
name: osp-tickets
description: '[Process & team] Decide whether and how to decompose a work item into slices or behavior tickets before implementation; owns slice validity, coverage, and ordering. Not for ticket execution, sizing, or dispatch.'
---

# OSP Tickets

The PM's decomposition-decision skill: when to slice, slice validity, and the wide-refactor exception.

## Trigger

- The PM (worker lead) runs it before the implement dispatch: feature-agile
  T-medium, the behavior stage of feature-refactor / bug-refactor, and
  mvp-greenfield stage 12.
- Not for ticket-graph execution (`osp-implement-spec`), size grading
  (`osp-triage`), TDD and route sizing (`osp-build`), or dispatch mechanics
  (the shared dispatch contract, `../osp-workflow/dispatch.md`).

## Modes

| Mode | Reference |
|---|---|
| decompose | `references/osp-tickets.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The decomposition decision is recorded in `.osp/plan.md` before the implement
  dispatch; no new client gate is opened.

## Stop

- Stop at the decomposition decision: no implementation, no dispatch execution,
  no size re-grade.

## References

- Full contract: `references/osp-tickets.md`
- Child delivery: `../osp-feature/routes/feature-agile.md`
- Ticket-graph execution: `../osp-build/references/osp-implement-spec.md`
- Size rubric: `../osp-triage/triage.md`
