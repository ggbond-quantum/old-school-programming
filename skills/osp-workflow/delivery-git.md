# OSP delivery and git (shared contract)

> Shared contract, not a skill: commit gate, delivery commit flow, commit
> messages, stage PR, state commits, branch model, merge queue ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).

## Commit request

Every commit goes through `.osp/commit-request.json`:

```json
{
  "role": "engineer",
  "item": "K43",
  "session": "docs/specs/<file>.md",
  "message": "feat: ...",
  "files": ["exact/path"],
  "evidence": "command -> result",
  "status": "approved"
}
```

- **Delivery routes.** The producing role reports files and evidence to the
  worker lead, who writes the request (`role` names the producer), reviews
  scope/files/evidence/item state, sets `status: approved`, and commits.
  One request per commit; the reviewer's PASS verdict is cited in the batch
  evidence. Producing roles never run `git commit`.
- **State commits.** Owned by `## Worker-lead state commits` below. A refusal
  is expected behavior; never use `--no-verify`.

## Delivery commit flow (requirement first, post-review batch)

Delivery commits are owned by the worker lead, not each producing role:

1. **Requirement commit.** After the framing gate, the worker lead commits
   the requirement artifact (PRD overview + phase document for T-large,
   otherwise the Spec) as the review baseline; producer `pm`.
2. **Work without commits.** Design/implementation documents, code, tests,
   and worklogs stay uncommitted; the reviewer reviews the worktree against
   the requirement commit (`base:<req-sha>`), including untracked files.
3. **Post-review batch.** After the reviewer verdict (no open Blocker/High)
   and applicable client gates pass, the worker lead commits in order:
   1. architecture documents (ADR/TRD/SAD deltas; producer `architect`);
   2. implementation documents (the finalized Spec/plan; producer `pm` or the
      named design role);
   3. code and tests (producer `engineer`);
   4. `.osp/` worklogs, board, and plan (producer `pm`); derived-record
      rules: `## Worklog timing`.
4. **Review failure.** No batch is committed; findings return to the worker
   chain (the PM presents any client decision). A scope change returns to
   framing for a new requirement commit.
5. **Hand-off to the router.** The worker lead sends the done signal (branch
   head, commit list, worklog paths, reviewer verdict); the router runs the
   merge queue.

Teaching reviews create no commits, work item, or merge; they return advice
in the conversation.

## Worklog timing

- Delivery worklog records and kanban `done=` notes are gate-derived
  (`worklog.md`), never hand-typed; they ride in the post-review `.osp/`
  batch.
- Decision records go through `osp_events.py` at event time, never deferred
  to a commit.

## Commit messages

Conventional Commits in English: `type(scope): subject`, imperative, <=72
chars, no period; footer `Refs: K<n>`; one-way doors add `BREAKING CHANGE:`;
no emoji or AI attribution; one module per commit.
`osp_commit_gate.check_commit_message` enforces types/header/footer at
commit-msg. State commits: `chore(state): ...`; no `role:` exception.

## Stage PR (review artifact)

A stage PR is a review artifact, never a merge mechanism. One PR per parent
`K<n>`, updated per batch; the router's first pass decides readiness only.
Form, body fields, branch rules, first-pass checklist:
`skills/osp-pr/SKILL.md`.

## Worker-lead state commits

The worker lead writes kanban/plan/child-index changes under its own role id
(`pm`) in the post-review `.osp/` batch; state commits carry no source or
document content. Content commits name their producing role.

## Branch model

- **Rule: one delivery work item = one branch = one worktree.** The router
  creates the item branch (`feat/`, `fix/K<n>-<slug>`, `exp/`, or
  `mvp/K<n>-<slug>` as the type dictates) and one worktree before the PM
  handoff, recording the
  `orca worktree create` receipt. Orca unavailable: the item stays `blocked`
  (`../osp-dispatch/SKILL.md`, Recovery); no host fallback. Delivery workers work serially
  in that worktree; per-role session child branches are retired for delivery
  work.
- Two writers must not touch the same file on the branch at the same time;
  the worker lead serializes the worker chain.
- One Bug, one branch; T-large keeps sequential structural batches and one
  merge. Up to three T-small Bugs in one subsystem may share a merge+accept
  checkpoint, each with its own commits and regression test.
- A T-large Feature or Bug keeps its one branch with expand -> migrate ->
  contract tickets and one merge; no child Ks.
- A standalone Experiment uses `exp/K<n>-<slug>` and merges once at close;
  the verdict ticket authorizes the merge. A child Experiment never opens
  its own branch.
- Parent-branch mode: any child Spec/plan carrying `parent: K<n>` delivers
  on the parent branch — no child branch or per-child merge; the parent
  merges once at close. Execution: `../osp-build/references/implement-spec.md`,
  `../osp-tickets/SKILL.md`.
- Every working branch is based on `main` / `master`, never on another
  working branch.

## Merge queue and cross-work-item refresh

- The router is the single merge queue: one merge lands on an integration
  branch at a time, and the worker lead's done signal opens the queue; the
  worker lead never merges.
- Refresh is merge-forward onto the current integration head; never rebase,
  force-push, or rewrite a reviewed branch. A candidate records `base:<sha>`,
  and a moved head makes its ticket stale.
- T-small Bug batch merges one branch at a time in dependency order, then
  regression risk, then item id; same-file or same-test-surface Bugs never
  share a checkpoint. Ordering, preconditions, commands, refusals:
  `skills/osp-pr/references/merge.md`.