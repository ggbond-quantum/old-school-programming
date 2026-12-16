---
name: osp-integrated-acceptance
description: '[Testing & quality] Prove the integrated result and baselines: evidence table, full verification, acceptance checks, and the merge+accept ticket. Not for child acceptance or review.'
---

# OSP Integrated Acceptance

Prove that the integrated parent result meets the parent criteria and the mainline baseline before merge and close.

## Trigger

- Prove the integrated result and baselines: evidence table, full verification, acceptance checks, and the merge+accept ticket
- All MVP children are done, or all T-large Feature/Bug tickets are done, after propagation and the post-propagation document review, before merge/accept.
- Not for child acceptance or review.

## Procedure

1. Use when all MVP children are done (or all T-large Feature/Bug tickets are done), after propagation and the post-propagation document review, and before merge/accept. Do not use for child-level acceptance, a code review, or the merge itself. The client accepts the integrated result once; the merge remains a separate gate.
2. Inputs: the parent Spec and the SAD or change-level TRD when the project uses them; MVP child Specs/plans and child commits, or the T-large Spec and its ticket set; the mainline or behavior baseline and the document review when durable documents changed; the merge gate.
3. Verify every MVP child (or T-large ticket) is done and the parent branch is coherent.
4. Build the integration evidence table: each parent criterion, the child or ticket and commit that covers it, the command or observation, and the result.
5. Run the project's full verification suite. For a T-large parent, run the baseline mode `verify` (`references/baseline.md`). In **MVP mode**, also run the README quickstart from a clean environment (fresh clone-equivalent directory and a clean dependency install) and the SAD/PRD checks. Record the exact output.
6. Check the change-level TRD when a major technical route changed. Check the SAD views, decision log, living documents, and docs index only where the project uses them and the change affects them; a document type the project does not use is not applicable. When durable documents changed, the post-propagation `osp-doc-review` has no open Blocker/High. Run `python scripts/osp_sad_check.py` when the version pair moved.
7. Check that `osp-code-review` has no open Blocker/High and that the parent diff contains only the intended child work and writeback.
8. Prepare one merge+accept ticket: summary, evidence, merge danger (door and blast radius), SAD/change-TRD and ADR links, commit list, review verdicts, and residual risks.
9. The client accepts in one checkpoint (for an MVP, personally runs the demo). The `osp-pr` merge recipe (`../osp-pr/references/merge.md`) performs the merge; the router closes the parent.
10. Output shape: write the `## Integrated acceptance` section in the parent Spec with the columns `| Parent criterion | Child/commit | Command/observation | Result |`; for a T-large parent replace `Child/commit` with `Ticket/commit` and add the behavior-contract, structure-goal, and final behavior/fix evidence; for an MVP parent add the clean-environment quickstart result, the SAD/PRD consistency result, and the client demo record.
11. Outputs: `## Integrated acceptance` in the parent Spec; the evidence table and the SAD/change-TRD check; one merge+accept ticket and the acceptance record.

## Recipes

| Recipe | Read when |
|---|---|
| `references/baseline.md` | Baseline mode: `record` and `verify` the mainline or behavior baseline for T-large Feature/Bug lanes |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Acceptance gate: all MVP children or T-large tickets are done, every parent criterion is evidenced, the Bug or T-large behavior baseline is green, the change TRD/SAD views/decision log are current where the project uses them and the change affects them, the SAD check passed when the version pair moved, the affected documents are current, no Blocker/High is open, and the client accepts. For an MVP parent, the clean-environment quickstart and the client demo also pass. The merge gate remains separate.
- Baseline gate (`references/baseline.md`): commands and expected results exist and pass before target design; the baseline stays green after every structural batch and at integrated acceptance; P0 containment is the only Bug exception, recorded and counted in the budget; a T-large structural lane has no red-baseline exception.
- Done evidence: the evidence table, command outputs, document review verdict, change-TRD/SAD check, merge+accept ticket, client decision, and merge commit.

## Stop

- A missing child, ticket, or criterion blocks acceptance.
- A red Bug or T-large behavior baseline blocks acceptance; a Bug allows the P0 containment exception, a T-large structural lane does not.
- A missing SAD update, or a missing change TRD when a major technical route changed, blocks acceptance for an architecture-relevant change when the project uses those documents.
- A behavior change in a structural batch blocks acceptance; it belongs in the final behavior/fix batch.
- An MVP whose quickstart fails from a clean environment is not done; an MVP whose SAD and code disagree blocks acceptance until the architect corrects the SAD.
- A failed document review returns to propagation; a rejected acceptance returns to the failing MVP child, T-large ticket, or design; no merge.
- No code changes, merge, or acceptance on unverified claims.
- No skipped document review when durable documents changed.
- Never self-accept.
