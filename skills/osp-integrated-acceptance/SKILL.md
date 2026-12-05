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

Use when all children are done, after propagation and the post-propagation
document review, and before merge/accept.

Do not use for a child-level acceptance, a code review, or the merge itself.

## Inputs

- The parent Spec, SAD, and change-level TRD.
- Child Specs/plans and child commits.
- The mainline baseline and the document review.
- The merge gate.

## Procedure

1. Verify every child is done and the parent branch is coherent.
2. Build the integration evidence table: each parent criterion, the child and
   commit that covers it, the command or observation, and the result.
3. Run the project's full verification suite. For a Bug parent, call
   `osp-baseline` mode `verify` and record the exact output.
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

## Outputs

- `## Integrated acceptance` in the parent Spec.
- The evidence table and the SAD/change-TRD check.
- One merge+accept ticket and the acceptance record.

## Gates

The integrated acceptance gate: all children done, every parent criterion
evidenced, the Bug baseline green, the change TRD/SAD views/decision log
current, the SAD check passed when the version pair moved, documents current,
no open Blocker/High, and the client accepts. The merge gate remains separate.

## Failure and stop rules

- A missing child or criterion blocks acceptance.
- A red baseline blocks acceptance unless the P0 containment exception applies.
- A missing change TRD or SAD update blocks acceptance for an
  architecture-relevant change.
- A failed document review returns to propagation.
- A rejected acceptance returns to the failing child or design; no merge.

## Done and evidence

Show the evidence table, command outputs, document review verdict,
change-TRD/SAD check, merge+accept ticket, client decision, and merge commit.

## Boundaries

- No code changes, merge, or acceptance on unverified claims.
- No skipped document review.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.
