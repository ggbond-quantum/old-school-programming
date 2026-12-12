---
name: osp-problem-definition
description: '[Requirements & product] Define the problem first: brainstorm the six dimensions, grill the open frontier with at most four questions per round, and repeat the confirmed picture back to the user. Not for bug reproduction, architecture decisions, or algorithm protocols.'
---

# OSP Problem Definition

Turn a vague request into a confirmed problem statement before any durable
document is written.

## Trigger

- A new Feature, a new project, or a request too vague to specify.
- Not for bug reproduction, architecture decisions, algorithm protocols, or
  fact lookup.

## Steps

| Step | Reference |
|---|---|
| 1 brainstorming | `references/osp-brainstorming.md` |
| 2 grill | `references/osp-grill.md` |
| 3 repeat | `references/osp-repeat.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-problem-definition.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-problem-definition.md`; never self-accept.

## References

- Full contract: `references/osp-problem-definition.md`
- Step 1: `references/osp-brainstorming.md`
- Step 2: `references/osp-grill.md`
- Step 3: `references/osp-repeat.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
