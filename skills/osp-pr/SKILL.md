---
name: osp-pr
description: '[Process & team] Open and maintain the stage PR, then run the local merge gate with a human approval ticket. Not for deep code review.'
---

# OSP PR

Open and maintain the stage PR, then run the local merge gate with a human approval ticket.

## Trigger

- Open and maintain the stage PR, then run the local merge gate with a human approval ticket.
- Each commit batch forms a PR delivered to the router; each batch updates it and triggers a stage review request.
- Not for deep code review.

## Procedure

1. Every commit batch forms a PR delivered to the router, from the working branch to its base (`main` or `master`). Create the working branch from `main` or `master`; never from another working branch. One parent work item (`K<n>` when the OSP board is in use) has one PR; each batch updates it and triggers a stage review request.
2. Pick the PR form; the local package is not a remote PR, so state the form in the body so nobody mistakes it for a hosted review.

| Context | Form |
|---|---|
| Local (default) | Local PR package: branch, base/head SHA, PR body, router review request |
| Remote | Real PR from the working branch to `main` / `master`, same contract |

3. Keep branch and granularity: one PR per parent work item (`K<n>` on the OSP board); commits accumulate on the working branch; a delivery item has one branch and one worktree and the PR head stays that branch; do not open a PR per child or per commit (one parent, one PR, one final merge). Each batch sends the router a stage delta (base SHA -> head SHA), the PR body update, and the review verdict when review was required, otherwise the route lead's evidence sign-off. For T-small, the PR package and the router first pass may be folded into the batched merge/accept checkpoint; the evidence and the ticket still exist.
4. Write the PR body. The title follows the repository's commit convention (Conventional Commits when the repo uses it); use the domain language from `docs/CONTEXT.md` when the project has one; keep prose brief and use the smallest view that makes the point clear.

   ```markdown
   ## Summary

   <diagram, diff-sketch, or tree>

   ## Evidence

   - **Before:** <screenshot/output/failing test run>
     **After:** <screenshot/output/passing test run>

   ## Merge Danger

   **Door:** <one-way or two-way>
   **Blast Radius:** <one-word description>

   ## Links

   - Primary document: <Spec or `.osp/plan.md`>
   - ADR/TRD: <path or none>
   - Commits: <base>..<head>
   - Review verdict: <clean / findings resolved / deferred list / route-lead
     sign-off when review was not required>
   ```

5. The router does the first pass: scope (every changed file is inside the primary document's scope); evidence (tests, RED/GREEN, criterion-to-evidence, and the review verdict or route-lead evidence sign-off when review was not required); risk (one-way door, blast radius, open Blocker/High, deferred Mediums); decision (approve and continue, or open a decision ticket; silence blocks). If no client decision is needed, the router approves and the stage continues; otherwise the router opens a decision ticket. The router owns both the PR first pass and the branch merge gate; neither is a deep code review. For T-small, this first pass may be the route lead's evidence sign-off, batched with the merge and accept checkpoints.
6. The merge gate is a separate integration check owned by the `merge` recipe (`references/merge.md`).

## Recipes

| Recipe | Read when |
|---|---|
| `references/merge.md` | Merge mode: run the local branch merge gate with a human approval ticket |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done evidence: the working branch starts from `main`/`master` with base and head SHAs recorded; the PR body has Summary, Evidence, Merge Danger, links, commit list, and the review verdict or route-lead sign-off; the router first pass is recorded and a decision ticket exists when needed; the PR is updated after each batch with no merge yet.
- The local package and remote PR share the same contract; the merge gate is a separate integration check.

## Stop

- No auto-merge; no push without approval.
- No hosted merge; the stage PR is a review artifact and never authorizes the merge.
- No final merge; the merge gate recipe owns it.
- No deep code review; `osp-code-review` owns it.
- No PR per child or per commit.
- Never self-accept.
