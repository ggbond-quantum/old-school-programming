---
name: osp-pr
description: '[Process & team] Open and maintain the stage PR, then run the local merge gate with a human approval ticket. Not for deep code review.'
---

# OSP PR

Open and maintain the stage PR, then run the local merge gate with a human approval ticket.

## Trigger

- Open and maintain the stage PR, then run the local merge gate with a human approval ticket
- Not for deep code review.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-pr.md` |
| merge | `references/osp-merge.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.

## Stop

- Stop at the boundary defined in `references/osp-pr.md`; never self-accept.

## References

- See Boundaries in the full contract.
