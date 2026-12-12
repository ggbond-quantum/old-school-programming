---
name: osp-attention
description: '[Process & team] The attention protocol: create decision tickets, apply mandatory vs consultation rules, schedule the three attention slots, present checkpoint digests, and enforce the silence defaults. Use when a route lead opens, answers, expires, or presents attention tickets.'
---

# OSP Attention

Human attention is the scarce resource. This skill owns the only queue allowed
to consume it. The ticket schema, presentation rules, slots, checkpoint digest,
and silence defaults live in the full contract.

## Trigger

- Open, answer, expire, withdraw, or supersede an attention ticket.
- Present a checkpoint digest, or apply a ticket's deadline and default action.
- Not for board-only state changes; use `osp-board`.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-attention.md` |

## Gates

- Every ticket has a reversibility and a default action.
- Mandatory tickets never auto-execute.
- The slot count matches the global ledger.
- Every ticket records `presented_by` and `proxy`.

## Stop

- Stop when the ticket is answered, expired, withdrawn, or superseded.
- Never infer consent from silence; irreversible work blocks.

## References

- Full contract: `references/osp-attention.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- Teaching and explanation rules: `../osp-workflow/teaching.md`
