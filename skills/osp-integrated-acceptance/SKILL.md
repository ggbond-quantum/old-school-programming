---
name: osp-integrated-acceptance
description: '[Testing & quality] Prove the integrated parent result and record or verify baselines: evidence table, full verification, mainline or behavior baseline (build, entry smoke, golden path, full suite, characterization tests), Bug baseline verify, refactor baseline verify, MVP SAD/PRD and clean-environment checks, document review verdict, and the merge+accept ticket. Use when recording a baseline, verifying a baseline, or accepting an integrated parent. Not for child acceptance, code review, or the merge itself.'
---

# OSP Integrated Acceptance

## Purpose

Prove that the integrated parent result meets the parent criteria and the
mainline baseline before merge and close. The client accepts the integrated
result once; the merge remains a separate gate.

## When / When not

Use when all children are done (or all refactor tickets are done), after
propagation and the post-propagation document review, and before merge/accept.
This includes an MVP parent with child Features.

Do not use for a child-level acceptance, a code review, or the merge itself.

## MVP mode

When the board row's type is `mvp`, the parent has child Features and the
product is a first release. In this mode:

- Verify every child is done and the parent branch is coherent.
- Run the project's full verification suite and the reproducible local verify
  command; record the exact output.
- Run the README quickstart from a clean environment (fresh clone-equivalent
  directory and a clean dependency install) and record the commands and output.
- Check the SAD and PRD agree with the implementation at the root `VERSION`
  version; run `python scripts/osp_sad_check.py` and the docs index check.
- Require the client to run the demo path personally and record the acceptance.
- Prepare one merge+accept ticket; the client accepts the MVP and the single
  merge.

## Refactor mode

When the board row's type is `refactor`, the parent has no child Ks; the unit of
completion is the ticket set in the Refactor Spec. In this mode:

- Verify every ticket is done and the parent branch is coherent.
- Run `osp-baseline` mode `refactor` verify and record the exact output.
- Collect the behavior-contract evidence (public assertions did not change) and
  the structure-goal evidence (the target seam, deletion test,
  coupling/locality).
- Check the change TRD, ADR, SAD views/decision log, and docs index.
- Prepare one merge+accept ticket; the client accepts the structure and the
  behavior-preservation result, not a changed user experience.

## Inputs

- The parent Spec, SAD, and change-level TRD.
- Child Specs/plans and child commits, or the Refactor Spec and its tickets.
- The mainline or behavior baseline and the document review.
- The merge gate.

## Procedure

1. Verify every child (or refactor ticket) is done and the parent branch is
   coherent.
2. Build the integration evidence table: each parent criterion, the child or
   ticket and commit that covers it, the command or observation, and the result.
3. Run the project's full verification suite. For a Bug parent, call
   `osp-baseline` mode `verify`; for a refactor parent, call `osp-baseline` mode
   `refactor` verify. For an MVP parent, also run the clean-environment
   quickstart and the SAD/PRD checks. Record the exact output.
4. Check that the change-level TRD exists and links the SAD/ADR/Spec, that the
   affected SAD views and decision log are current, that living documents and
   the docs index are current, and that the post-propagation `osp-doc-review`
   has no open Blocker/High. Run `python scripts/osp_sad_check.py` when the
   version pair moved.
5. Check that `osp-code-review` has no open Blocker/High and that the parent
   diff contains only the intended child work and writeback.
6. Prepare the merge+accept ticket: summary, evidence, merge danger (door and
   blast radius), Spec/ADR links, commit list, review verdicts, and residual
   risks.
7. The client accepts in one checkpoint. `osp-merge` performs the merge; the
   router closes the parent (PM in relay).

## Output shape

```markdown
## Integrated acceptance

| Parent criterion | Child/commit | Command/observation | Result |
|---|---|---|---|
```

For a refactor parent, replace `Child/commit` with `Ticket/commit` and add the
behavior-contract and structure-goal evidence. For an MVP parent, add the
clean-environment quickstart result, the SAD/PRD consistency result, and the
client demo record.

## Outputs

- `## Integrated acceptance` in the parent Spec.
- The evidence table and the SAD/change-TRD check.
- One merge+accept ticket and the acceptance record.

## Gates

The integrated acceptance gate: all children or refactor tickets done, every
parent criterion evidenced, the Bug or refactor baseline green, the change
TRD/SAD views/decision log current, the SAD check passed when the version pair
moved, documents current, no open Blocker/High, and the client accepts. For an
MVP parent, the clean-environment quickstart and the client demo also pass. The
merge gate remains separate.

## Failure and stop rules

- A missing child, ticket, or criterion blocks acceptance.
- A red Bug or refactor baseline blocks acceptance; a Bug allows the P0
  containment exception, a refactor does not.
- A missing change TRD or SAD update blocks acceptance for an
  architecture-relevant change.
- A behavior change in a refactor blocks acceptance; re-triage to Feature.
- An MVP whose quickstart fails from a clean environment is not done; fix the
  foundation or the affected child.
- An MVP whose SAD and code disagree blocks acceptance; the architect corrects
  the SAD first.
- A failed document review returns to propagation.
- A rejected acceptance returns to the failing child, ticket, or design; no
  merge.

## Done and evidence

Show the evidence table, command outputs, document review verdict,
change-TRD/SAD check, merge+accept ticket, client decision, and merge commit.

## Boundaries

- No code changes, merge, or acceptance on unverified claims.
- No skipped document review.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| baseline | `references/osp-baseline.md` | `osp-baseline` |
