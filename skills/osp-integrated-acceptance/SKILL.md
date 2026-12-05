---
name: osp-integrated-acceptance
description: 'Prove the integrated parent result: evidence table, full verification, Bug baseline verify, SAD/change-TRD checks, document review verdict, and the merge+accept ticket. Not for child acceptance, code review, or the merge itself.'
---

# OSP Integrated Acceptance

## Purpose

Prove that the integrated parent result meets the parent criteria and the
mainline baseline before merge and close. The client accepts the integrated
result once; the merge remains a separate gate.

## When / When not

Use when all children are done (or all refactor tickets are done), after
propagation and the post-propagation document review, and before merge/accept.

Do not use for a child-level acceptance, a code review, or the merge itself.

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
   `refactor` verify. Record the exact output.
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
7. The client accepts in one checkpoint. `osp-merge` performs the merge; the AM
   closes the parent.

## Output shape

```markdown
## Integrated acceptance

| Parent criterion | Child/commit | Command/observation | Result |
|---|---|---|---|
```

For a refactor parent, replace `Child/commit` with `Ticket/commit` and add the
behavior-contract and structure-goal evidence.

## Outputs

- `## Integrated acceptance` in the parent Spec.
- The evidence table and the SAD/change-TRD check.
- One merge+accept ticket and the acceptance record.

## Gates

The integrated acceptance gate: all children or refactor tickets done, every
parent criterion evidenced, the Bug or refactor baseline green, the change
TRD/SAD views/decision log current, the SAD check passed when the version pair
moved, documents current, no open Blocker/High, and the client accepts. The
merge gate remains separate.

## Failure and stop rules

- A missing child, ticket, or criterion blocks acceptance.
- A red Bug or refactor baseline blocks acceptance; a Bug allows the P0
  containment exception, a refactor does not.
- A missing change TRD or SAD update blocks acceptance for an
  architecture-relevant change.
- A behavior change in a refactor blocks acceptance; re-triage to Feature.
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
