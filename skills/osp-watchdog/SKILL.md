---
name: osp-watchdog
description: '[Process & team] The route-lead watchdog duty: check gate health, docs index, front matter, board, attention queue, and the worktree; derive the normal/degraded/frozen circuit; record failures and run the weekly review. Use at dispatch, checkpoints, and session start.'
---

# OSP Watchdog

The watchdog is a route-lead duty, not a daemon. It runs before every dispatch
(light), at every checkpoint (full), on SessionStart, and on optional external
ticks. The check list, circuit rules, failure recording, weekly review, and
cleanup commands live in the full contract.

## Trigger

- Check gate health, docs index, front matter, board, attention queue,
  gate-bypass, or the worktree.
- Run at dispatch, at a checkpoint, on session start, or when a weekly review
  or cleanup is requested.
- Not for editing the board or the attention queue; use `osp-board` or
  `osp-attention`.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-watchdog.md` |

## Gates

- The watchdog ran before dispatch and at the checkpoint.
- The circuit is recorded; degraded/frozen stops new work.
- Failure classes are recorded with an owner and first response.

## Stop

- Stop when the circuit is normal and the `Health` row is written.
- Degraded/frozen: stop new dispatch and open the required ticket.

## References

- Full contract: `references/osp-watchdog.md`
- Attention queue: `../osp-attention/SKILL.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
