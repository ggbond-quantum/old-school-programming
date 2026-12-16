---
name: osp-board
description: '[Process & team] Manage the cross-session board and sprint planning: add, move, list rows, seed from specs, and validate the board.'
---

# OSP Board

## Trigger

- Board operations (add, move, list) or a sprint-planning request: readiness
  gate, seed tracking, status view, validate, or fix.

## Procedure

1. Read `.osp/kanban.md`; show the table plus one count per status before
   acting.
2. Operations (edit the markdown file directly):
   - Add: append a row with the next free `K<n>` id, task text, status
     `backlog`, Spec path, current timestamp, empty note.
   - Move: change only the row's status and `updated` cells.
3. The done move is hard-gated by judgement, not a CLI: before setting `done`,
   read the row's Spec and require no unchecked `- [ ]` criterion. If any
   remain, list them and leave the row unchanged.
4. Report the changed row plus the counts line.
5. Sprint planning (readiness gate, seeding, status, validate, fix) follows
   `references/sprint-planning.md`.

## Recipes

| Recipe | Read when |
|---|---|
| `references/sprint-planning.md` | Sprint planning: readiness gate, seed tracking on PASS, status view, validate, or fix the board |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.

## Stop

- Never fake a `done` status, bypass the done gate, or create a second
  tracking file.
- Never self-accept.