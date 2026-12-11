---
name: osp-doc
description: '[Process & team] Own durable documents: decide, scaffold, sync, propagate changes, and review for inconsistency or stale references.'
---

# OSP Doc

Own durable documents: decide, scaffold, sync, propagate changes, and review for inconsistency or stale references.

## Trigger

- Own durable documents: decide, scaffold, sync, propagate changes, and review for inconsistency or stale references
- See Boundaries in the full contract.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-doc.md` |
| doc-review | `references/osp-doc-review.md` |
| propagate | `references/osp-propagate.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-doc.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-doc.md`; never self-accept.

## References

- Full contract: `references/osp-doc.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- doc-review: `references/osp-doc-review.md`
- propagate: `references/osp-propagate.md`
