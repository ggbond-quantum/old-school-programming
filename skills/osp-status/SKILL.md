---
name: osp-status
description: 'Show OSP status — the three-line status (current task / last action / next step), enforcement mode (OBSERVING/ARMED), and recent block previews. Use at any time.'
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
