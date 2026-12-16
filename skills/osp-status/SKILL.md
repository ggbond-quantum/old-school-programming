---
name: osp-status
description: '[Process & team] Show status, enforcement mode, block previews, and the seven-workflow usage guide.'
---

# OSP Status

Show status, enforcement mode, block previews, and the seven-workflow usage guide.

## Trigger

- Show status, enforcement mode, block previews, and the seven-workflow usage guide.
- The user asks "where am I / what's next", or explicitly asks how to use OSP, which workflow to choose, or where to start.

## Procedure

1. Read `.osp/state.md` (three-line status and step count).
2. Read `.osp/contract.json` (enforcement mode and boundary configuration).
3. Read the last 5 entries of `.osp/ledger.jsonl` (tail only if large).
4. Present to the user, compactly:
   - **Three-line status**: what is being done / what was just done / what is next
   - **Mode**: OBSERVING (observe and record only, no blocking) or ARMED (machine-enforced)
   - **Recent entries**: one line each — time, event, file involved, and the reason code that *would* fire (if any)
5. If the ledger contains `would_block: true` entries, remind the user: in OBSERVING mode these are previews of "what ARMED would block"; `/osp-arm` switches modes.
6. If `.osp/` does not exist, suggest running `/osp-init` first.
7. For the usage-guide intent, follow `references/help.md` instead of reading project state.

## Recipes

| Recipe | Read when |
|---|---|
| `references/help.md` | The user explicitly asks how to use OSP, which workflow to choose, or where to start; a static guide that reads no project state |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Status report: the three-line status, mode, and the last 5 ledger entries each with its would-fire reason code; `would_block: true` entries are shown as OBSERVING previews.
- Usage guide: the four workflows and two reviews only, answered in the user's language, with no project-state reads and no role or skill catalog.

## Stop

- Read-only: never edit `.osp/` state or switch modes on the user's behalf.
- No block explanations here; point to `/osp-why`.
- Never invent a workflow or menu code outside the help guide.
- Never self-accept.
