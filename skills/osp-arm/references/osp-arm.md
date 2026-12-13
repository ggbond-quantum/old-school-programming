# OSP Arm

Perform the following:

1. Read `.osp/contract.json` and present the current configuration: mode
   (OBSERVING = observe and record only; ARMED = machine-enforced), files scope
   (null = unrestricted; a list = whitelist), deps policy (ask/allow), and hash
   policy (ask/allow).
2. Ask which item to change; confirm only the named items and leave the others
   untouched.
3. On confirmation, use the Edit tool to change the matching field of
   `.osp/contract.json`, keeping the JSON structure and other fields intact.
4. Read the file back, repeat the new configuration, and remind: OBSERVING only
   records (see `would_block` previews via `/osp-status`), ARMED machine-denies
   out-of-bounds actions, and `/osp-why` explains any denial.
5. Optional progression: observe for a few rounds, check that the `would_block`
   previews match expectations, then switch to ARMED.
