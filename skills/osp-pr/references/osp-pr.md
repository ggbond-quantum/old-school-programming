# OSP PR

## Overview

Every commit batch forms a PR delivered to the router. The working branch is
created from `main` or `master`; the PR goes from the working branch to that
base. One parent work item (`K<n>` when the OSP board is in use) has one PR;
each batch updates it and triggers a stage review request.

The router does the first pass: scope, files, evidence, risk, and one-way
doors. If no client decision is needed, the router approves and the stage
continues; otherwise the router opens a decision ticket. The merge gate is a
separate integration check.

## PR form

| Context | Form |
|---|---|
| L0 (default) | Local PR package: branch, base/head SHA, PR body, router review request |
| L1 / remote | Real PR from the working branch to `main` / `master`, same contract |

The local package is not a remote PR; state the form in the body so nobody
mistakes it for a hosted review.

For T-small, the PR package and the router first pass may be folded into the
batched merge/accept checkpoint; the evidence and the ticket still exist.

## Branch and granularity

- Create the working branch from `main` or `master`; never from another working
  branch.
- One PR per parent work item (`K<n>` on the OSP board); batch commits
  accumulate on the working branch.
- A delivery item has one branch and one worktree; the PR head stays that
  branch.
- Each batch sends the router a stage delta (base SHA -> head SHA), the PR body
  update, and the review verdict when review was required, otherwise the route
  lead's evidence sign-off.
- Do not open a PR per child or per commit; one parent, one PR, one final merge.

## PR body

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

- Title follows the repository's commit convention (Conventional Commits when
  the repo uses it).
- Use the domain language from `docs/CONTEXT.md` when the project has one.
- Keep prose brief; use the smallest view that makes the point clear.

## Router first pass

- Scope: every changed file is inside the primary document's scope.
- Evidence: tests, RED/GREEN, criterion-to-evidence, and the review verdict or
  route-lead evidence sign-off when review was not required.
- Risk: one-way door, blast radius, open Blocker/High, deferred Mediums.
- Decision: approve and continue, or open a decision ticket; silence blocks.
- The router owns both the PR first pass and the branch merge gate; neither is a
  deep code review.
- For T-small, this first pass may be the route lead's evidence sign-off,
  batched with the merge and accept checkpoints.

## Boundaries

- No auto-merge; no push without approval.
- No hosted merge; the stage PR is a review artifact and never authorizes the
  merge.
- No final merge; `osp-merge` owns the branch merge gate.
- No deep code review; `osp-code-review` owns it.
- No PR per child or per commit.

## Done and evidence

- The working branch starts from `main`/`master`; base and head SHAs are
  recorded.
- The PR body has Summary, Evidence, Merge Danger, links, commit list, and the
  review verdict or route-lead sign-off.
- The router first pass is recorded; a decision ticket exists when needed.
- The PR is updated after each batch; no merge has happened yet.
