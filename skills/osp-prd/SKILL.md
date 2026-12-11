---
name: osp-prd
description: '[Requirements & product] Create, update, or validate the product brief, PRFAQ, PRD, and UX flows. Not for document rendering or office-file editing.'
---

# PRD (OSP)

Create, update, or validate the product brief, PRFAQ, PRD, and UX flows.

## Trigger

- Create, update, or validate the product brief, PRFAQ, PRD, and UX flows
- Not for document rendering or office-file editing.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-prd.md` |
| prfaq | `references/osp-prfaq.md` |
| product-brief | `references/osp-product-brief.md` |
| ux | `references/osp-ux.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-prd.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-prd.md`; never self-accept.

## References

- Full contract: `references/osp-prd.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- prfaq: `references/osp-prfaq.md`
- product-brief: `references/osp-product-brief.md`
- ux: `references/osp-ux.md`
