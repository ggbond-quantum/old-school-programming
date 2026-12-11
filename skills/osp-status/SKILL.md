---
name: osp-status
description: '[Process & team] Show OSP status and the beginner usage guide: the three-line status (current task, last action, next step), enforcement mode (OBSERVING/ARMED), recent block previews, and the seven user-facing workflows with when to use each, when not to, the first step, and what the user decides. Use at any time, or when the user asks how to use OSP or which workflow to choose.'
---

# OSP Status

Perform the following:

1. Read `.osp/state.md` (three-line status and step count).
2. Read `.osp/contract.json` (enforcement mode and boundary configuration).
3. Read the last 5 entries of `.osp/ledger.jsonl` (tail only if large).
4. Present to the user, compactly:
   - **Three-line status**: what is being done / what was just done / what is next
   - **Mode**: OBSERVING (observe and record only, no blocking) or ARMED (machine-enforced)
   - **Recent entries**: one line each — time, event, file involved, and the reason code that *would* fire (if any)
5. If the ledger contains `would_block: true` entries, remind the user: in OBSERVING mode these are previews of "what ARMED would block"; `/osp-arm` switches modes.
6. If `.osp/` does not exist, suggest running `/osp-init` first.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| help | `references/osp-help.md` | `osp-help` |
