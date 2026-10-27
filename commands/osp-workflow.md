---
名称: osp-workflow
描述: The user-to-development workflow entry point (Phase 2, single agent, serial). Walks a new requirement or a bug through intent mining → docs → build → write-back, wearing the role cards in roles/ at each stage, and bootstraps .osp/plan.md from the active Spec (activating the Stop evidence gate). Use when starting any structured task.
---

Perform the following:

0. **Line selection**: ask the user — or infer and confirm in one sentence — whether this is a NEW REQUIREMENT or a BUG.

1. **Requirement line** (new requirements; analyst hat — read `roles/osp-analyst/SKILL.md` first):
   a. **Intent mining at one pause**: ask ALL clarifying questions in ONE batch (goal, users, boundaries, what "done" looks like). Do not start building before the user confirms — this is the HITL requirement-confirmation pause.
   b. **Size the task** (per docs/README.md): T-small → skip durable docs; T-medium → `/osp-doc plan` + `/osp-doc spec`; T-large → `/osp-doc prd` + `/osp-doc trd` + `/osp-doc spec` + plan.
   c. Create the docs via /osp-doc (architect hat for PRD/TRD structure: `roles/osp-architect/SKILL.md`); fill the Spec's acceptance criteria as a checkable `- [ ]` list.

2. **Bug line** (defects; engineer hat: `roles/engineer/SKILL.md`):
   a. **Reproduce first**: write a failing test or a minimal repro command (RED) before touching the fix.
   b. Fix following the old-school-programming skill: smallest correct change, one error at a time, no new features while red.
   c. Verify the test turns GREEN; report the red→green evidence to the user.

3. **Bootstrap the session checklist** (both lines): create or refresh `.osp/plan.md` in the documented format:
   - `Task:` one line; `Stage:` one of `requirement → spec → dev → write-back`
   - Completion criteria mirrored from the active Spec as `- [ ]` checkboxes
   - Write-back items from the Spec's Write-back check
   Also set the `Current task` line in `.osp/state.md` (it mirrors the kanban doing row). Update the `Stage:` line as you progress.
   Also ensure the task has a kanban row: `python scripts/osp_board.py add "<task>" --spec <spec path>` if it is not on the board yet, then `move <id> doing`.

4. **Build** (engineer hat — `roles/engineer/SKILL.md` is your working contract): follow the old-school-programming skill for all code (small steps, three essentials per step; the hooks are watching in ARMED mode).

5. **Write-back close-out** (reviewer hat — `roles/reviewer/SKILL.md`): execute the Spec's Write-back check — new decision → ADR; conventions/architecture changed → TRD; structure changed → `python scripts/osp_init.py`; then check off every criterion in BOTH the Spec and `.osp/plan.md` before declaring done. Then move the kanban row to done via `python scripts/osp_board.py move <id> done` — if it REFUSES, finish the listed criteria first; never hand-edit the board.

6. **Never argue with the evidence gate**: if the Stop hook bounces the wrap-up, either finish the unchecked criteria or mark stale ones as updated — never bypass.

Role cards live in `roles/` — read the named card at stage entry, one at a time, never eagerly. The workflow is deliberately single-agent: one agent wears these hats in sequence. Parallel agents, handoff files, and pull-claim arrive in Phase 5 — at that point a task card simply assigns a role card to a sub-agent; no workflow rewrite.
