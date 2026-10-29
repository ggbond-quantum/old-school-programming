---
name: osp-board
description: 'The cross-session task pool (.osp/kanban.md) — add/move/list task rows through a hard gate: a done move requires the row''s Spec criteria all checked. backlog/doing/blocked/done lifecycle; plan.md keeps the session role; state.md''s Current task mirrors the doing row.'
---

# OSP Board

Perform the following:

1. Run `python scripts/osp_board.py list` — show the board (table + per-status counts) before acting.
2. Operations:
   - Add: `python scripts/osp_board.py add "<task text>" --spec docs/specs/<spec>.md` (new rows start in backlog)
   - Move: `python scripts/osp_board.py move <id> backlog|doing|blocked|done`
3. The done move is hard-gated: if the output starts with `REFUSED`, read the missing criteria it lists, finish them or update the Spec, then move again. Never hand-edit statuses in the file — the gate exists to keep "done" honest.
4. Report compactly to the user: the moved row plus the counts line.
