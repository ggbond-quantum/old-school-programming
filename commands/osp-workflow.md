---
名称: osp-workflow
描述: The user-to-development workflow entry point (Phase 2, single agent, serial). Walks a new requirement or a bug through intent mining → docs → build → write-back, and bootstraps .osp/plan.md from the active Spec (activating the Stop evidence gate). Use when starting any structured task.
---

Perform the following:

0. **Line selection**: ask the user — or infer and confirm in one sentence — whether this is a NEW REQUIREMENT or a BUG.

1. **Requirement line** (new requirements):
   a. **Intent mining at one pause**: ask ALL clarifying questions in ONE batch (goal, users, boundaries, what "done" looks like). Do not start building before the user confirms — this is the HITL requirement-confirmation pause.
   b. **Size the task** (per docs/README.md): T-small → skip durable docs; T-medium → `/osp-doc plan` + `/osp-doc spec`; T-large → `/osp-doc prd` + `/osp-doc trd` + `/osp-doc spec` + plan.
   c. Create the docs via /osp-doc and fill the Spec's acceptance criteria as a checkable `- [ ]` list.

2. **Bug line** (defects):
   a. **Reproduce first**: write a failing test or a minimal repro command (RED) before touching the fix.
   b. Fix following the old-school-programming skill: smallest correct change, one error at a time, no new features while red.
   c. Verify the test turns GREEN; report the red→green evidence to the user.

3. **Bootstrap the session checklist** (both lines): create or refresh `.osp/plan.md` in the documented format:
   - `Task:` one line; `Stage:` one of `requirement → spec → dev → write-back`
   - Completion criteria mirrored from the active Spec as `- [ ]` checkboxes
   - Write-back items from the Spec's Write-back check
   Also set the `Current task` line in `.osp/state.md`. Update the `Stage:` line as you progress.

4. **Build**: follow the old-school-programming skill for all code (small steps, three essentials per step; the hooks are watching in ARMED mode).

5. **Write-back close-out**: execute the Spec's Write-back check — new decision → ADR; conventions/architecture changed → TRD; structure changed → `python scripts/osp_init.py`; then check off every criterion in BOTH the Spec and `.osp/plan.md` before declaring done.

6. **Never argue with the evidence gate**: if the Stop hook bounces the wrap-up, either finish the unchecked criteria or mark stale ones as updated — never bypass.

The workflow is deliberately single-agent: one agent plays the analyst and the engineer in sequence. Parallel roles, handoff files, and pull-claim arrive in Phase 5 — do not add them here.
