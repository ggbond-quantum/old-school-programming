---
name: osp-propagate
description: '[Process & team] Propagate an accepted change back into the living documents (write-back): change-TRD links, SAD views and decision log, CONTEXT, README, and the docs index. Not for new decisions, code changes, or document review.'
---

# OSP Propagate

Write an accepted change back into the living documents and the indexes.

## Trigger

- After child delivery, and after a decision that changes durable documents.
- Not for a typo fix, a new decision, or a document review.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-propagate.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-propagate.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-propagate.md`; never self-accept.

## References

- Full contract: `references/osp-propagate.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
