# OSP delivery and git (shared contract)

> Shared contract, not a skill. Owns the commit gate, the delivery commit
> flow, commit messages, the stage PR artifact, worker-lead state commits, the
> branch model, and the merge queue. Split from `protocol.md`
> ([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).
> Merge-gate ordering detail, preconditions, commands, and refusals:
> `skills/osp-pr/references/osp-merge.md`.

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

- **Delivery routes.** The producing role reports its files and evidence to the
  worker lead; the worker lead writes the request on the producing role's
  behalf (the `role` field names the producer), reviews scope, files, evidence,
  and item state, then sets `status: approved` and executes the commit. One
  request per commit; the reviewer's PASS verdict is cited in the evidence of
  the post-review batch. The producing roles never run `git commit`.
- **State commits.** The worker lead writes `.osp/` worklog, board, and plan
  commits with its own role id; they carry no source or document content.
- A refusal is expected behavior; never use `--no-verify`.

## Delivery commit flow (requirement first, post-review batch)

A delivery item uses one branch and one worktree; its commits are owned by the
worker lead, not by each producing role:

1. **Requirement commit.** After the framing gate, the worker lead commits the
   requirement artifact: the PRD overview and phase document for a T-large item,
   or the Spec at every other tier. This commit is the review baseline; the
   producer is `pm`.
2. **Work without commits.** Design documents, implementation documents, code,
   tests, and worklogs stay in the worktree. The reviewer reviews the worktree
   against the requirement commit (`base:<req-sha>`), including untracked files.
3. **Post-review batch.** Only after the reviewer verdict has no open
   Blocker/High and the client gates that apply have passed, the worker lead
   commits in this order:
   1. architecture documents (ADR/TRD/SAD deltas; producer `architect`);
   2. implementation documents (the finalized Spec/plan; producer `pm` or the
      named design role);
   3. code and tests (producer `engineer`);
   4. `.osp/` worklogs, board, and plan (producer `pm`). The delivery
      `worker-done` worklog records and kanban `done=` notes are already
      auto-derived by the commit gate's post-commit hook; this state commit
      only batches the derived files — nobody types them by hand.
4. **Review failure.** No batch is committed; the worker lead takes the
   findings, presents any client decision if needed, and re-runs the worker
   chain. A scope change returns to framing and produces a new requirement
   commit.
5. **Hand-off to the router.** The worker lead records the done signal with the
   branch head, the commit list, the worklog paths, and the reviewer verdict;
   the router then runs the merge queue.

Decision routes keep stage-boundary document commits; they have no code, no
requirement/batch split, and no merge.

## Worklog timing

- Delivery worklog records are derived, not authored: `osp_commit_gate.py`
  post-commit appends one `worker-done` record per gated commit (item,
  message, files capped at 8, commit hash, evidence from the request) and sets
  the kanban `done=<hash>` note, idempotent per (item, commit). The full files
  list stays authoritative in `.osp/commit-history/`.
- The derived records ride in the post-review `.osp/` batch; the batch's
  evidence cites the artifact commits. Decision records (dispatch, ask,
  escalation, merge) are written by `osp_events.py` at event time, never by
  hand — see `skills/osp-workflow/osp-worklog.md`.

## Commit messages

- Conventional Commits in English: `type(scope): subject`; imperative, <=72
  characters, no period.
- Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `build`,
  `ci`.
- Body explains what and why, not how; footer `Refs: K<n>`; a one-way door adds
  `BREAKING CHANGE:`.
- No emoji or AI attribution; one module per commit.
- `osp_commit_gate.check_commit_message` is reserved for this rule. Enforcement
  is deferred to the hook change; the deferral is recorded in the review/PR ADR.

## Stage PR (review artifact)

A stage PR is a review artifact, never a merge mechanism; `Merge and accept` is
the only integration path. One PR per parent `K<n>`, updated per batch; the
router's first pass only decides readiness, not a deep code review. Form, body
fields, branch rules, and the first-pass checklist: `skills/osp-pr/SKILL.md`.

## Worker-lead state commits

The worker lead writes kanban/plan/child-index changes with its own role id
(`pm`) in the post-review `.osp/` batch; a state commit carries no source or
document content, and one writer per file holds. A content commit names its
producing role; the reviewer's verdict is the independent check.

## Branch model

- **Rule: one delivery work item = one branch = one worktree.** The router
  creates the item branch (`feat/K<n>-<slug>`, `fix/K<n>-<slug>`,
  `exp/K<n>-<slug>`, or `mvp/K<n>-<slug>` as the type dictates) and one
  worktree; every delivery worker (PM, architect, algo-designer, engineer,
  reviewer) works in that same worktree, serially;
  per-role session child branches are retired for delivery work.
- An MVP parent Feature has one branch; its child Feature Ks commit sequentially
  on that branch and the parent merges once at close. Do not open a branch per
  child.
- Two writers must not touch the same file on the branch at the same time; the
  worker lead serializes the worker chain.
- One Bug has one branch; a T-large Bug keeps one branch with sequential
  structural batches and one merge. Up to three T-small Bugs in the same
  subsystem may share one merge+accept checkpoint; each keeps its own commits
  and regression test.
- A T-large Feature or Bug keeps its one branch with expand -> migrate ->
  contract tickets and one merge; no child Ks.
- A standalone Experiment uses `exp/K<n>-<slug>` and merges once at close,
  folded into the verdict/writeback; the verdict ticket authorizes the merge.
  A child Experiment never opens its own branch.
- Parent-branch mode: an MVP child Spec/plan carries `parent: K<n>`; delivery
  commits land on the parent branch, the parent verification runs after the
  child, and no child branch or per-child merge is created.
- The router creates the item branch and worktree before the PM handoff; when
  Orca is available it records the `orca worktree create` receipt. If Orca is
  unavailable, the host creates the branch and worktree itself. Every role
  works serially in the one work-item working tree.
- Every working branch is based on `main`/`master`, never on another working
  branch.

## Merge queue and cross-work-item refresh

- The router is the single merge queue: one merge lands on an integration
  branch at a time, and the worker lead's done signal opens the queue; the
  worker lead never merges.
- Refresh is merge-forward onto the current integration head; never rebase,
  force-push, or rewrite a reviewed branch. A candidate records `base:<sha>`,
  and a moved head makes its ticket stale.
- T-small Bug batch merges one branch at a time in dependency order, then
  regression risk, then item id; same-file or same-test-surface Bugs do not
  share a checkpoint. Stale-base handling, batch ordering detail,
  preconditions, gate commands, and the refusal table:
  `skills/osp-pr/references/osp-merge.md`.