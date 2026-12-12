---
name: osp-prd
description: '[Requirements & product] Maintain the PRD: a living overview with the phase table, plus one frozen document per phase, opened only for a new feature or a major change. Not for technical requirements, architecture, or implementation specs.'
---

# PRD (OSP)

The product requirements baseline: one living overview and one document per
phase.

## Trigger

- Problem definition is complete (the repeat is confirmed): write or update the
  PRD overview and the phase document.
- Not for technical requirements, architecture, or implementation specs.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-prd.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-prd.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-prd.md`; never self-accept.

## References

- Full contract: `references/osp-prd.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
