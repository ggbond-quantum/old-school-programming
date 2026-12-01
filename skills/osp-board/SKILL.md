---
name: osp-board
description: 'The cross-session task pool (.osp/kanban.md) — add/move/list task rows through a hard gate: a done move requires the row''s Spec criteria all checked. backlog/doing/blocked/done lifecycle; plan.md keeps the session role; state.md''s Current task mirrors the doing row.'
---

# OSP Board

Perform the following:

1. Read `.osp/kanban.md` and show the table plus one count per status before acting.
2. Operations (edit the markdown file directly):
   - Add: append a row with the next free `K<n>` id, the task text, status `backlog`, the Spec path, the current timestamp, and an empty note.
   - Move: change only the row's status and `updated` cells.
3. The done move is hard-gated by judgement, not a CLI: before setting `done`, read the row's Spec and require that it has no unchecked `- [ ]` criterion. If any remain, list them and leave the row unchanged; finish the work or amend the Spec first.
4. Never fake a `done` status and never create a second tracking file. Report the changed row plus the counts line.
