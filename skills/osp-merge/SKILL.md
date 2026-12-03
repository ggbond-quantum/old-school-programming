---
name: osp-merge
description: 'The local branch merge gate: verify the worker branch passed the commit gate, run the AM first pass on the branch diff, open a mandatory merge ticket, wait for human approval, merge with --no-ff, and record the merge. Use when a worker returns worker-done and the branch is ready for integration.'
---

# OSP Merge (L1)

This project merges **local branches only**. There is no PR, no remote review,
and no auto-merge. The merge ticket is mandatory; silence blocks.

## Preconditions

- The worker branch exists and the commit gate passed on it.
- The PR first pass is approved, or its decision ticket is resolved.
- The branch has a worklog line with the commit hash and non-empty evidence.
- The main worktree is clean and checked out on `main`.
- Conflicts are resolved on the branch **before** the ticket.
- All three Git hooks call `osp_commit_gate` (gate online).

The AM reviews both the stage PR and the branch merge; this gate is the
integration check, not a deep code review.

## 1. AM first pass

```
python scripts/osp_merge_gate.py check --item K<n> --branch <branch> \
  --commit <hash> --ticket D<n> --message "<merge message>" \
  --scope <brief May edit path> [--scope <path>] \
  [--main <integration-branch>]
```

`--main` is optional: the gate uses `main`, then `master`, then the current
branch, and refuses when none resolves. The first pass checks branch-ahead,
commit-on-branch, the hooks, worklog evidence, the diff scope, merge conflicts,
and a clean integration branch. It only decides "ready for the human"; it is not
a deep code review. Every file must fall inside the brief's May edit paths;
anything else is refused.

## 2. Open the mandatory merge ticket

Append an `opened` event to `.osp/inbox.jsonl` (AM is the only writer):

```json
{"ts":"...","event":"opened","id":"D<n>","item":"K<n>","type":"merge",
 "human_required":true,"reversibility":"two-way",
 "question":"Merge <branch> into main with: <message>?",
 "options":[{"label":"approve","summary":"merge","consequence":"main moves"},
            {"label":"hold","summary":"wait","consequence":"branch stays open"}],
 "recommendation":"approve","evidence":["commit:<hash>","pytest: ..."],
 "blast_radius":"main branch","deadline":null,"default_action":"block",
 "requester":"am","channel":"am_chat","status":"open",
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
If recording fails after a successful merge, report it and repair the files —
never re-merge.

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
| `merge conflicts` | resolve on the branch, then open the ticket |
| `worktree has uncommitted` | commit or discard tracked changes on main |
| `is not ahead` | nothing to merge |
| `cannot resolve the integration branch` | pass `--main` explicitly |

## Prohibitions

- No merging without an approved ticket; no auto-merge.
- No PR-hosted merge in this project; local branches only.
- No `--no-verify`, no force-push, no rewriting the worker branch.
- No closing the work item at merge; acceptance is a separate gate.
