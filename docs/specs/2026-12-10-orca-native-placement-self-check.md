---
id: spec-2026-12-10-orca-native-placement-self-check
type: spec
work_item: K94
status: accepted
supersedes: docs/specs/2026-12-09-am-direct-bot-handoff.md
owner: am
created: 2026-12-10
---

# Spec: Orca-native placement and the placement self-check

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-10
- Status: accepted
- Traces to: [Orca worktrees model](https://orca.dev/docs/model/worktrees);
  [multi-repo projects](https://orca.dev/docs/model/multi-repo-projects);
  [ADR 2026-12-10](../adr/2026-12-10-orca-native-placement.md)
- Tech refs: `roles/am/SKILL.md`, `roles/pm/SKILL.md`,
  `skills/osp-workflow/SKILL.md`, `skills/osp-workflow/protocol.md`,
  `skills/osp-dispatch/SKILL.md`, `tests/test_osp_dispatch_placement.py`,
  `tests/test_osp_dispatch_session_branch.py`,
  `tests/test_osp_am_direct_bot_handoff.py`

## Background

Orca is worktree-native: every task gets its own git worktree (own branch, own
files, own agent terminals); branch and worktree are born together; placement
follows Orca's own project settings (the client moved the workspace base to
D:). The current OSP contract contradicts this: it forces a handoff to run
without a worktree in the project path, forces a client-confirmed
`Worktree root:` on the repo's drive, pins `worktree-base-path` to it, refuses
the C: default, and treats "path outside the root" as a placement failure.
The client wants OSP to follow Orca's own placement rules instead, with a
role-level placement self-check that asks the user before creating a missing
worktree or branch.

## Goals and non-goals

**Goals**

- One shared placement self-check step, executed by every role that receives a
  stage, in both modes.
- Work item maps to one Orca workspace (worktree) with branch
  `feat/K<n>-<slug>`; placement decided by Orca, OSP follows receipts.
- Remove the OSP-side Worktree-root path contract.

**Non-goals**

- K91 stop rules stay verbatim (failed handoff blocks; no worker substitute).
- L1 worker dispatch machinery (one child worktree per bot session, branch
  `<work-item-branch>/<role>-s<n>`, integration back into the work-item
  branch) stays; only the root-pinning checks change to receipt-following.
- Multi-repo task-folder alignment is out of scope (single-repo project).

## Decisions

| # | Decision |
|---|---|
| D1 | Placement self-check is a shared protocol step: (1) verify the session's workspace maps to the work item (correct repo, correct branch); (2) missing worktree or missing work-item branch → ask the user before creating (`orca worktree create` with explicit branch name), never create silently; (3) wrong checkout (e.g. the main checkout) → switch to the item's workspace or ask; (4) record the outcome in the worklog. |
| D2 | Direct mode: the AM bot pre-creates the item workspace via `orca worktree create` before handoff (an optimization); the receiving role's self-check is the fallback. |
| D3 | Relay mode: pm as front role runs the same self-check; no AM required. |
| D4 | Cut: the `Worktree root:` record obligation, the same-drive / outside-repo restriction, the `worktree-base-path` pinning verification, the C: default refusal, and the "path outside root = placement failure" rule. `Project dir:` (project path) stays recorded in plan.md as the repo ground truth. |
| D5 | Worker dispatch placement follows the `orca worktree create` receipt path; OSP never second-guesses drives or roots. Workspace name is `K<n>-<slug>`; the work-item branch stays `feat/K<n>-<slug>`; no committing on main. |
| D6 | Tests that pinned the old contract (`test_osp_dispatch_placement.py`, `test_osp_dispatch_session_branch.py`) are rewritten to assert the receipt-following and self-check contract; the handoff regression test extends with the self-check. |

## Acceptance criteria

- [ ] AC1 protocol.md carries the four-step placement self-check and am/pm SKILL reference it instead of restating mode-specific placement rules.
- [ ] AC2 No live text enforces `Worktree root`, same-drive, worktree-base-path pinning to a client root, the C: refusal, or root-escape placement failure (grep clean in roles/, skills/, tests/).
- [ ] AC3 Missing worktree/branch leads to a user question, not silent creation (am + pm + protocol text and tests assert this).
- [ ] AC4 `Project dir:` record obligation and the `feat/K<n>-<slug>` / no-commit-on-main rules remain in force.
- [ ] AC5 K91 stop rules unchanged: `tests/test_osp_am_direct_bot_handoff.py` still passes; full pytest suite passes.
- [ ] AC6 SAD decision log and views synced where they mention the placement contract.
