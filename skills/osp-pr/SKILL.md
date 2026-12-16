---
name: osp-pr
description: '[Process & team] Open and maintain the stage PR, then run the local merge gate with a human approval ticket. Not for deep code review.'
---

# OSP PR

## Trigger

- A commit batch is delivered to the router and needs a stage PR and review request.
- Not for deep code review.

## Procedure

1. Every commit batch forms a PR from the working branch to its base (`main` or `master`); branch from `main`/`master`, never from another working branch. Each batch updates the item's one PR and triggers a stage review request.
2. Pick the form and state it in the body — the local package is not a hosted review:

| Context | Form |
|---|---|
| Local (default) | Local PR package: branch, base/head SHA, PR body, router review request |
| Remote | Real PR from the working branch to `main`/`master`, same contract |

3. One PR per parent item (`K<n>`); commits accumulate on the working branch — one branch, one worktree, PR head stays that branch; no PR per child or commit. Each batch sends the router the stage delta (base -> head SHA), PR body update, and review verdict (or route-lead sign-off). For T-small, package and first pass may fold into the batched merge/accept checkpoint; evidence and ticket still exist.
4. Write the PR body: title per the repo's commit convention; domain language from `docs/CONTEXT.md`; brief prose, smallest clear view.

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
     sign-off>
   ```

5. Router first pass: scope (every changed file inside the primary document's scope); evidence (tests, RED/GREEN, criterion-to-evidence, review verdict or sign-off); risk (door, blast radius, open Blocker/High, deferred Mediums); decision — approve, or open a decision ticket; silence blocks. The router owns the first pass and the merge gate; neither is a deep code review. For T-small this may be the route lead's sign-off, batched with merge and accept.
6. The merge gate is a separate integration check owned by the `merge` recipe (`references/merge.md`).

## Recipes

| Recipe | Read when |
|---|---|
| `references/merge.md` | Merge mode: run the local branch merge gate with a human approval ticket |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done evidence: branch from `main`/`master` with base/head SHAs; PR body with Summary, Evidence, Merge Danger, links, commit list, review verdict or sign-off; router first pass recorded, decision ticket when needed; PR updated per batch, no merge yet.

## Stop

- No auto-merge, no push without approval, no hosted merge; the stage PR never authorizes the merge.
- No final merge — the merge gate recipe owns it; no deep code review — `osp-code-review` owns it.
- No PR per child or per commit.
- Never self-accept.