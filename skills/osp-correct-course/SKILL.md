---
name: osp-correct-course
description: '[Process & team] Assess a major mid-execution change, record the ADR, amend the active Spec, and block the affected board row. Not for a small fix, a new feature, or an open diagnosis.'
---

# Correct Course (OSP)

Manage a significant change without losing the evidence trail.

## Trigger

- New evidence invalidates an approved Spec or decision: a failing test, a
  discovered constraint, a stakeholder decision, or a requirement that turned
  out wrong.
- Not for a small fix, a brand-new feature, or a diagnosis that is still open.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-correct-course.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-correct-course.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-correct-course.md`; never self-accept.

## References

- Full contract: `references/osp-correct-course.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
