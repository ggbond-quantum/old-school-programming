---
id: spec-2026-12-08-am-dispatch-branch-session
type: spec
work_item: K90
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-08
---

# Spec: AM dispatch — working directory first, one child branch per bot session

- Date: 2026-12-08
- Status: active
- traces_to: ADR `docs/adr/2026-12-08-am-dispatch-branch-session.md`

## Background

K89 fixed the Orca project worktree base path, but `worker-start --worktree
new-child` still nests under the AM bot's own workspace (often on C:), and OSP
does not capture the client's working directory at intake or bind a branch to a
bot session. This Spec pins the AM dispatch norm that closes both gaps.

## Acceptance criteria

- [x] The AM role requires the working directory before triage, asks the client
      when it is missing, forbids a default or C: fallback, and records
      `Project dir: <absolute path>` plus `Worktree root: <absolute path>` in
      `.osp/plan.md` (evidence: role text).
- [x] `osp-triage` refuses to create a work item until the plan carries
      `Project dir:` and records the path in the triage worklog line.
- [x] `osp-dispatch` verifies the Orca project `worktree-base-path` equals the
      recorded `Worktree root:` (or a subdirectory of it), outside the
      repository working tree, before the first dispatch, and sets it with
      `orca project setup-update` when missing or different.
- [x] `osp-dispatch` creates each worker branch with `orca worktree create
      --repo <selector> --name <name> --branch <work-item-branch>/<role>-s<n>
      --base-branch <work-item-branch>` and starts the worker with
      `worker-start --worktree path:<path>`; `new-child` and `new-top-level`
      are prohibited (evidence: skill text and a regression test).
- [x] `protocol.md` states that one child branch belongs to one bot session,
      is never reused, and is integrated into the work-item branch and released
      when the session ends.
- [x] `scripts/osp_events.py worker-start` accepts and records `worktree_id`
      alongside `orca_session_id`; a test covers the written worklog record.
- [x] The regression test fails before the change and passes after; the full
      suite passes (365 passed, 2 skipped after the change).
- [x] No unrelated files changed.

## Write-back check

- [x] ADR accepted and linked from this Spec.
- [x] SAD decision log and execution-transport text updated.
- [x] Docs index rebuilt and checked.
- [x] No change TRD required (contract text and one worklog field only).
