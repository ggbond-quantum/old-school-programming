# OSP Merge

Local branches only: no PR-hosted merge, no remote review, no auto-merge. The
stage PR never authorizes the merge; the merge ticket is mandatory and silence
blocks. The router owns the stage PR and the merge; this gate is the
integration check, not a deep code review — the reviewer verdict stays
independent.

## Preconditions

Enforced by `scripts/osp_merge_gate.py`; prepare before the ticket:

- Commit gate passed on the worker branch; all three Git hooks call
  `osp_commit_gate`.
- The worker lead signaled done: branch head, commit list, reviewer verdict
  (or route-lead evidence sign-off when review was not required), worklog
  paths. One delivery item = one branch, one worktree; no ticket-level merge.
- Stage PR first pass approved or its decision ticket resolved; the PR head
  stays the work-item branch.
- A worklog line carries the commit hash and non-empty evidence.
- Integration worktree clean on the explicit integration branch
  (`main`/`master`); candidate refreshed onto its head with verification
  re-run; conflicts resolved on the branch **before** the ticket.

## Merge queue

- One merge lands on an integration branch at a time; no concurrent merges
  to `main`/`master` (merger authority: `../../osp-workflow/protocol.md`).
- After any merge, every other branch targeting that integration branch is
  stale: merge the new head into it, re-run verification and the first pass
  before its ticket.
- A T-small Bug batch merges one branch at a time in the batch ticket's order;
  Bugs touching the same file or test surface do not share a checkpoint.
- Refresh is merge-forward. Never rebase, force-push, or rewrite a reviewed
  branch.

## 1. Router first pass

```
python scripts/osp_merge_gate.py check --item K<n> --branch <branch> \
  --commit <hash> --ticket D<n> --message "<merge message>" \
  --scope <brief May edit path> [--scope <path>] \
  [--main <integration-branch>]
```

`--main` is optional: the gate tries `main`, `master`, then the current branch
and refuses when none resolves. The check covers branch-ahead,
commit-on-branch, hooks, worklog evidence, diff scope (files inside the brief's
May edit paths), conflicts, and a clean integration branch; it decides "ready
for the human" only. Trailing commits after the evidenced one are allowed only
when they touch `.osp/` alone (the gate-derived state folds, K144); any content
commit after it refuses.

Record the integration head as `base:<sha>` in the ticket evidence; a head
move before approval makes the ticket stale — refresh, re-run verification
and this pass, update the evidence.

## 2. Open the mandatory merge ticket

Append an `opened` event to `.osp/inbox.jsonl` (the router writes its own
merge ticket; use `am`/`am_chat`):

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

The ticket records the exact branch and message; missing or changed values are
refused at merge time. Message convention
(`skills/osp-workflow/delivery-git.md`): `chore(merge): land K<n> <scope>`
header, `Refs: K<n>` footer.

## 3. Human approval

Append an `answered` event with `"answer":"approve"` (or `"approved"`). Never
infer approval from silence; `default_action` is `block`.

## 4. Merge and record

```
python scripts/osp_merge_gate.py merge --item K<n> --branch <branch> \
  --commit <hash> --ticket D<n> --message "<the ticket message>" \
  --scope <path> [--scope <path>] [--main <integration-branch>]
```

Re-runs the first pass, merges `--no-ff`, records the merge event (worklog
line, board note `merge=<hash>`, docs-index refresh). A `base:<sha>` mismatch
is stale: refresh and re-approve. The work-item branch merges to `main` once
at close. If recording fails after a successful merge, repair the files —
never re-merge.

## 5. Close

After acceptance passes, check every criterion in the primary document (Spec
or `.osp/plan.md`), move the row to `done`, report branch, commits, ticket,
evidence. The merge alone does not close the item.

## Refusals

Gate refusals: `gate offline` (hooks), `not approved`/`not found` (ticket),
`does not match the approved ticket` (message/branch changed), `outside the
brief scope`, `no worklog evidence`, `stale base` (refresh, re-approve),
`merge conflicts` (resolve on the branch), `worktree has uncommitted`,
`is not ahead`, `cannot resolve the integration branch` (pass `--main`).

## Prohibitions

- No merge without an approved ticket; no auto-merge; silence blocks; the
  router is the single queue.
- No `--no-verify`, force-push, rebase, or rewriting the worker branch.
- No closing the work item at merge; acceptance is a separate gate.