---
name: osp-arm
description: '[Process & team] Switch the OSP enforcement mode and boundary configuration (OBSERVING ⇄ ARMED, files scope, deps/hash policies). Every change must be confirmed item by item with the user first.'
---

# OSP Arm

Perform the following:

1. Read `.osp/contract.json` and present the current configuration to the user:
   - Mode (OBSERVING = observe and record only; ARMED = machine-enforced)
   - files scope (null = unrestricted; a list = whitelist)
   - deps policy (ask = confirm before manifest edits; allow = pass through)
   - hash policy (ask = confirm before unrequested hash operations; allow = pass through)
2. Ask which item the user wants to change. Confirm only the items the user names — never touch the others.
3. After confirmation, use the Edit tool to modify the matching field of `.osp/contract.json` (keep the JSON structure intact; other fields unchanged).
4. Read the file back to confirm the write, then repeat the new configuration to the user.
5. Remind: in OBSERVING mode hooks only record (see "would_block" previews via `/osp-status`); in ARMED mode out-of-bounds actions are machine-denied, and `/osp-why` explains any denial.

Suggested progression (optional, not enforced): observe in OBSERVING for a few rounds, check that the would_block previews in the ledger match expectations, then switch to ARMED — progressive adoption.
