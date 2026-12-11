---
name: osp-board
description: '[Process & team] The cross-session task pool and sprint planning: add, move, or list rows in .osp/kanban.md through the hard gate, seed the board and session checklist from ready Specs, summarize sprint progress, and validate or repair the board. Use when the user asks to show the board, run sprint planning, check implementation readiness, or fix the board.'
---

# OSP Board

Perform the following:

1. Read `.osp/kanban.md` and show the table plus one count per status before acting.
2. Operations (edit the markdown file directly):
   - Add: append a row with the next free `K<n>` id, the task text, status `backlog`, the Spec path, the current timestamp, and an empty note.
   - Move: change only the row's status and `updated` cells.
3. The done move is hard-gated by judgement, not a CLI: before setting `done`, read the row's Spec and require that it has no unchecked `- [ ]` criterion. If any remain, list them and leave the row unchanged; finish the work or amend the Spec first.
4. Never fake a `done` status and never create a second tracking file. Report the changed row plus the counts line.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| sprint-planning | `references/osp-sprint-planning.md` | `osp-sprint-planning` |
