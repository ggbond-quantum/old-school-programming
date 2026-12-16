---
name: osp-board
description: '[Process & team] Manage the cross-session board and sprint planning: add, move, list rows, seed from specs, and validate the board.'
---

# OSP Board

Manage the cross-session board and sprint planning: add, move, list rows, seed from specs, and validate the board.

## Trigger

- Manage the cross-session board and sprint planning: add, move, list rows, seed from specs, and validate the board.
- Board operations (add, move, list) or a sprint-planning request: readiness gate, seed tracking, status view, validate, or fix.

## Procedure

1. Read `.osp/kanban.md` and show the table plus one count per status before acting.
2. Operations (edit the markdown file directly):
   - Add: append a row with the next free `K<n>` id, the task text, status `backlog`, the Spec path, the current timestamp, and an empty note.
   - Move: change only the row's status and `updated` cells.
3. The done move is hard-gated by judgement, not a CLI: before setting `done`, read the row's Spec and require that it has no unchecked `- [ ]` criterion. If any remain, list them and leave the row unchanged; finish the work or amend the Spec first.
4. Never fake a `done` status and never create a second tracking file. Report the changed row plus the counts line.
5. For sprint planning — the readiness gate, seeding `.osp/kanban.md` and `.osp/plan.md` from `docs/specs/*.md`, the status view, validate, and fix — follow `references/sprint-planning.md`.

## Recipes

| Recipe | Read when |
|---|---|
| `references/sprint-planning.md` | Sprint planning: readiness gate, seed tracking on PASS, status view, validate, or fix the board |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done gate: a row moves to `done` only when its Spec has no unchecked `- [ ]` criterion; never fake a `done` status.
- Done evidence: the changed row plus the counts line.

## Stop

- Never fake a `done` status and never create a second tracking file.
- No bypass of the done gate; if criteria remain, list them and leave the row unchanged.
- Never self-accept.
