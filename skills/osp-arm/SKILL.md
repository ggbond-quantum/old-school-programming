---
name: osp-arm
description: '[Process & team] Switch the OSP enforcement mode and boundary configuration (OBSERVING/ARMED, files scope, deps/hash policies); confirm each change.'
---

# OSP Arm

Switch the OSP enforcement mode and boundary configuration (OBSERVING/ARMED, files scope, deps/hash policies); confirm each change.

## Trigger

- Switch the OSP enforcement mode and boundary configuration (OBSERVING/ARMED, files scope, deps/hash policies); confirm each change.
- The user wants to arm or disarm enforcement, or change one boundary field: files scope, deps policy, or hash policy.
- Not for reading current status (`/osp-status`) or explaining a denial (`/osp-why`).

## Procedure

1. Read `.osp/contract.json` and present the current configuration: mode (OBSERVING = observe and record only; ARMED = machine-enforced), files scope (null = unrestricted; a list = whitelist), deps policy (ask/allow), and hash policy (ask/allow).
2. Ask which item to change; confirm only the named items and leave the others untouched.
3. On confirmation, use the Edit tool to change the matching field of `.osp/contract.json`, keeping the JSON structure and other fields intact.
4. Read the file back, repeat the new configuration, and remind: OBSERVING only records (see `would_block` previews via `/osp-status`), ARMED machine-denies out-of-bounds actions, and `/osp-why` explains any denial.
5. Optional progression: observe for a few rounds, check that the `would_block` previews match expectations, then switch to ARMED.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Each change is confirmed by name before it is written; the JSON structure and every unnamed field stay intact.
- Done evidence: the re-read `.osp/contract.json` and the repeated new configuration.

## Stop

- No unconfirmed or unnamed field edits; leave the others untouched.
- Never self-accept.
