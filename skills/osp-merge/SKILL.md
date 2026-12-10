---
name: osp-merge
description: 'The local branch merge gate: verify the worker branch passed the commit gate, run the router first pass on the branch diff, open a mandatory merge ticket, wait for human approval, merge with --no-ff, and record the merge. Use when the worker lead signals item completion and the branch is ready for integration.'
---

# OSP Merge

This project merges **local branches only**. There is no PR-hosted merge, no
remote review, and no auto-merge. The stage PR is a review artifact; it never
authorizes the merge. The merge ticket is mandatory; silence blocks.

## Preconditions

- The worker branch exists and the commit gate passed on it.
- The worker lead signaled done: branch head, commit list, reviewer verdict, and
  worklog paths are on file. A delivery item has exactly one branch and one
  worktree; there is no ticket worktree or ticket-level merge.
- The stage PR first pass is approved, or its decision ticket is resolved. The
  stage PR head stays the work-item branch.
- The branch has a worklog line with the commit hash and non-empty evidence.
- The integration worktree is clean and checked out on `main`/`master`.
- The integration branch is explicit: `main`/`master` for the work-item merge.
- The candidate is refreshed onto the current integration head and its
  verification was re-run after the refresh.
- Conflicts are resolved on the branch **before** the ticket.
- All three Git hooks call `osp_commit_gate` (gate online).

The router reviews both the stage PR and the branch merge; this gate is the
integration check, not a deep code review. In `relay` the PM is also the
router, but the reviewer verdict stays independent.

## Merge queue

- The router is the only merger; one merge lands on an integration branch
  at a time. No concurrent merges to `main`/`master`.
- After any merge, every other active branch targeting that integration branch
  is stale. Refresh it by merging the new integration head into it, re-run its
  verification, and re-run the first pass before its ticket.
- A T-small Bug batch merges one branch at a time in the order recorded in the
  batch ticket; Bugs that touch the same file or test surface do not share a
  checkpoint.
- Refresh is merge-forward. Never rebase, force-push, or rewrite a reviewed
  branch.

## 1. Router first pass

```
python scripts/osp_merge_gate.py check --item K<n> --branch <branch> \
  --commit <hash> --ticket D<n> --message "<merge message>" \
  --scope <brief May edit path> [--scope <path>] \
  [--main <integration-branch>]
```

`--main` is optional: the gate uses `main`, then `master`, then the current
branch, and refuses when none resolves. Pass it only when the repository's
integration branch is non-standard; there is no ticket merge. The first pass
checks branch-ahead, commit-on-branch,
the hooks, worklog evidence, the diff scope, merge conflicts, and a clean
integration branch. It only decides "ready for the human"; it is not a deep code
review. Every file must fall inside the brief's May edit paths; anything else is
refused.

Record the integration head SHA as `base:<sha>` in the ticket evidence. If the
head moves before approval, the ticket is stale: refresh, re-run the
verification and this first pass, and update the evidence.

## 2. Open the mandatory merge ticket

Append an `opened` event to `.osp/inbox.jsonl` (the router writes its own
merge ticket; use `am`/`am_chat` in direct, `pm`/`pm_chat` in relay):

```json
{"ts":"...","event":"opened","id":"D<n>","item":"K<n>","type":"merge",
 "human_required":true,"reversibility":"two-way",
 "question":"Merge <branch> into main/master with: <message>?",
 "options":[{"label":"approve","summary":"merge","consequence":"integration branch moves"},
            {"label":"hold","summary":"wait","consequence":"branch stays open"}],
 "recommendation":"approve","evidence":["commit:<hash>","base:<sha>","pytest: ..."],
 "blast_radius":"integration branch","deadline":null,"default_action":"block",
 "requester":"<router id>","channel":"<router channel>","status":"open",
 "merge_branch":"<branch>","merge_message":"<message>"}
```

The ticket records the exact branch and merge message. A missing ticket, a
different message, or a different branch is a refusal at merge time.

## 3. Human approval

Append an `answered` event with `"answer":"approve"` (or `"approved"`). Never
infer approval from silence; `default_action` is `block`.

## 4. Merge and record

```
python scripts/osp_merge_gate.py merge --item K<n> --branch <branch> \
  --commit <hash> --ticket D<n> --message "<the ticket message>" \
  --scope <path> [--scope <path>] [--main <integration-branch>]
```

The command re-runs the first pass, merges with `--no-ff`, then records the
merge event: worklog line, board note `merge=<hash>`, and a docs-index refresh.
If the integration head moved, the re-run checks against the new head; a ticket
whose `base:<sha>` no longer matches is stale and must be refreshed and
re-approved. The work-item branch merges to `main` once at close. If recording
fails after a successful merge, report it and repair the files — never
re-merge.

## 5. Close

After the acceptance gate passes, check every Spec criterion, move the board
row to `done`, and report the branch, commits, ticket, and evidence. The merge
alone does not close the item.

## Refusals

| Refusal | Meaning |
|---|---|
| `gate offline` | a Git hook is missing or does not call `osp_commit_gate` |
| `not approved` / `not found` | the merge ticket is missing or unanswered |
| `does not match the approved ticket` | the merge message/branch changed |
| `outside the brief scope` | the branch touches files the brief did not allow |
| `no worklog evidence` | the commit gate is not proven for this commit |
| `stale base` | the integration head moved after the first pass; refresh, re-run, and re-approve |
| `merge conflicts` | resolve on the branch, then open the ticket |
| `worktree has uncommitted` | commit or discard tracked changes on main |
| `is not ahead` | nothing to merge |
| `cannot resolve the integration branch` | pass `--main` explicitly |

## Prohibitions

- No merging without an approved ticket; no auto-merge.
- No concurrent merges to one integration branch; the router is the single
  queue.
- No PR-hosted merge in this project; local branches only.
- No `--no-verify`, no force-push, no rebase, no rewriting the worker branch;
  refresh is merge-forward.
- No closing the work item at merge; acceptance is a separate gate.
