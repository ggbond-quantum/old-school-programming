---
name: osp-pr
description: '[Process & team] Open and maintain the stage PR, then run the local merge gate: one PR per parent work item, updated by each commit batch, a router first pass on the branch diff, a mandatory merge ticket with human approval, a --no-ff merge, and a merge record. Use when a batch is ready for review, a branch is ready to integrate, or the user asks to open a PR or merge. Not for the deep code review (use osp-code-review).'
---

# OSP PR

## Overview

Every commit batch forms a PR delivered to the router. The working branch is
created from `main` or `master`; the PR goes from the working branch to that
base. One parent `K<n>` has one PR; each batch updates it and triggers a stage
review request.

The router does the first pass: scope, files, evidence, risk, and one-way
doors. If no client decision is needed, the router approves and the stage
continues; otherwise the router opens a decision ticket. The merge gate is a
separate integration check. In `relay` the PM is the router.

## PR form

| Context | Form |
|---|---|
| L0 (default) | Local PR package: branch, base/head SHA, PR body, router review request |
| L1 / remote | Real PR from the working branch to `main` / `master`, same contract |

The local package is not a remote PR; state the form in the body so nobody
mistakes it for a hosted review.

## Branch and granularity

- Create the working branch from `main` or `master`; never from another working
  branch.
- One PR per parent `K<n>`; batch commits accumulate on the working branch.
- A delivery item has one branch and one worktree; the PR head stays that
  branch.
- Each batch sends the router a stage delta (base SHA -> head SHA), the PR body
  update, and the review verdict.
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

- Spec: <path>
- ADR/TRD: <path or none>
- Commits: <base>..<head>
- Review verdict: <clean / findings resolved / deferred list>
```

- Title follows Conventional Commits.
- Use the domain language from `docs/CONTEXT.md`.
- Keep prose brief; use the smallest view that makes the point clear.

## Router first pass

- Scope: every changed file is inside the Spec's scope.
- Evidence: tests, RED/GREEN, criterion-to-evidence, review verdict.
- Risk: one-way door, blast radius, open Blocker/High, deferred Mediums.
- Decision: approve and continue, or open a decision ticket; silence blocks.
- The router reviews both the PR and the branch merge; the PR first pass is not
  a deep code review.

## Boundaries

- No auto-merge; no push without approval.
- No hosted merge; the stage PR is a review artifact and never authorizes the
  merge.
- No final merge; `osp-merge` owns the branch merge gate.
- No deep code review; `osp-code-review` owns it.
- No PR per child or per commit.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The working branch starts from `main`/`master`; base and head SHAs are
  recorded.
- The PR body has Summary, Evidence, Merge Danger, links, commit list, and the
  review verdict.
- The router first pass is recorded; a decision ticket exists when needed.
- The PR is updated after each batch; no merge has happened yet.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| merge | `references/osp-merge.md` | `osp-merge` |
