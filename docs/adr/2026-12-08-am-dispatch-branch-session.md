---
id: adr-2026-12-08-am-dispatch-branch-session
type: adr
work_item: K90
status: accepted
supersedes: null
owner: architect
created: 2026-12-08
---

# ADR: AM dispatch — working directory first and one child branch per bot session

- Date: 2026-12-08
- Status: accepted (client confirmed in the K90 framing conversation)

## Context

K89 pinned Orca project worktrees to the repository drive, but two gaps remain.
First, a bot's `worker-start --worktree new-child` nests the new worktree under
the caller bot's own workspace; when the AM bot lives under
`C:\Users\<user>\orca\workspaces`, the child lands on C: even when the project
base path is correct. Second, OSP never captures the client's working directory
at intake and has no rule binding a branch to a bot session, so the AM can
create branches in whatever directory Orca happens to choose and can reuse one
branch across sessions.

Orca CLI facts: `orca worktree create` has no path flag; placement comes from the
project's `worktree-base-path` (`orca project setup-update --worktree-base-path`).
`--branch` names the branch and `--base-branch` selects its start ref.
`worker-start --worktree path:<path>` runs a worker in an existing worktree.

## Decision

1. Every client request begins with the working directory. If the client did not
   give one, the AM asks before triage; there is no default and no C: fallback.
   The absolute path is recorded in `.osp/plan.md` as `Project dir:`.
2. The AM also records `Worktree root:`: the directory under which Orca may
   create worktrees. It must be on the same drive as the project dir and outside
   the repository working tree. When `Project dir:` is the repository working tree
   itself, the AM proposes a sibling worktree root (for example
   `E:\orca\workspaces\<project>`) and the client confirms it.
3. Before the first dispatch, the AM verifies the Orca project
   `worktree-base-path` is the worktree root (or a subdirectory of it), setting
   it with `orca project setup-update` when missing or different.
4. The AM creates each worker branch explicitly with `orca worktree create`
   (`--repo`, `--name`, `--branch`, `--base-branch`) and starts the session with
   `worker-start --worktree path:<path>`. It never uses `new-child` or
   `new-top-level` for dispatch.
5. One child branch belongs to exactly one bot session window. The branch is
   named `<work-item-branch>/<role>-s<n>`, based on the work-item branch, and is
   never reused by another session. On session end the child branch integrates
   into the work-item branch and the worktree is released or removed.
6. Every dispatch records `worktree_id` and `orca_session_id` in the role
   worklog and the board note.

## Plain-language summary

The AM must know where work is allowed before it starts. It asks for the
working directory once and also records the root where Orca may create
worktrees — a folder on the same drive, outside the repository. It then creates
one fresh branch per bot chat window. No branch is shared by two chats, and no
worktree is created by asking Orca to make a child of the AM's own workspace —
that was the path that silently used the C: drive. The cost is one extra
question at intake and a branch per session to integrate and clean up; the
benefit is that every bot session is isolated, traceable, and stays on the drive
the client chose.

## Alternatives considered

- Keep `worker-start --worktree new-child` — rejected: it inherits the AM's
  workspace location and can land on C:.
- Accept a path per dispatch — rejected: `orca worktree create` has no path flag;
  placement is a project setting.
- One long-lived branch per bot — rejected: it breaks session isolation and
  makes two chats race on one branch.

## Consequences

- Positive: no implicit C: workspaces; each session has a unique branch and a
  recorded worktree/session pair; branch cleanup is bounded by session count.
- Negative / costs: one intake question; one branch per session to merge and
  release; the AM must read the created worktree path from the CLI receipt.
- Follow-ups: `osp-dispatch`, the AM role, triage, and the branch model in
  `protocol.md` carry the rule; a regression test pins the contract.
