---
name: osp-integrated-acceptance
description: '[Testing & quality] Prove the integrated result and baselines: evidence table, full verification, acceptance checks, and the merge+accept ticket. Not for child acceptance or review.'
---

# OSP Integrated Acceptance

Prove the integrated parent result meets the parent criteria and the mainline baseline before merge and close.

## Trigger

- All MVP children or all T-large Feature/Bug tickets done, after propagation and the post-propagation document review, before merge/accept.
- Not for child acceptance, code review, or the merge itself; the client accepts the integrated result once.

## Procedure

1. Inputs: the parent Spec and the SAD or change-level TRD when used; MVP child Specs/plans and commits, or the T-large Spec and tickets; the mainline or behavior baseline; the document review when durable documents changed; the merge gate.
2. Verify every child (or ticket) is done and the parent branch is coherent.
3. Build the integration evidence table: each parent criterion, the covering child/ticket and commit, the command or observation, the result.
4. Run the full verification suite; a T-large parent runs the baseline mode `verify` (`references/baseline.md`). In **MVP mode**, also run the README quickstart from a clean environment (fresh clone-equivalent directory, clean install) and the SAD/PRD checks. Record exact output.
5. Check the change-level TRD when a major technical route changed; SAD views, decision log, living documents, and docs index only where used and affected — unused types are not applicable. The post-propagation `osp-doc-review` has no open Blocker/High when durable documents changed. Run `python scripts/osp_sad_check.py` when the version pair moved.
6. `osp-code-review` has no open Blocker/High; the parent diff contains only intended child work and writeback.
7. Prepare one merge+accept ticket: summary, evidence, merge danger (door, blast radius), SAD/change-TRD and ADR links, commit list, review verdicts, residual risks.
8. The client accepts in one checkpoint (an MVP: personally runs the demo). The `osp-pr` merge recipe (`../osp-pr/references/merge.md`) performs the merge; the router closes the parent.
9. Write `## Integrated acceptance` in the parent Spec: `| Parent criterion | Child/commit | Command/observation | Result |`; T-large uses `Ticket/commit` plus behavior-contract, structure-goal, and final behavior/fix evidence; MVP adds the clean-environment quickstart, SAD/PRD consistency, and client demo record.

## Recipes

| Recipe | Read when |
|---|---|
| `references/baseline.md` | Baseline mode: `record` and `verify` the mainline or behavior baseline for T-large Feature/Bug lanes |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Acceptance gate: all children/tickets done, every parent criterion evidenced, baseline green, affected documents current, SAD check passed when the version pair moved, no open Blocker/High, client accepts; an MVP also passes the clean-environment quickstart and client demo. The merge gate stays separate.
- Baseline gate (`references/baseline.md`): commands and expected results pass before target design and after every structural batch; P0 containment is the only Bug exception, recorded and counted in the budget; no red-baseline exception in a T-large structural lane.
- Done evidence: evidence table, command outputs, document review verdict, change-TRD/SAD check, merge+accept ticket, client decision, merge commit.

## Stop

- A missing child, ticket, or criterion blocks acceptance.
- A red Bug or T-large behavior baseline blocks acceptance (Bug: P0 containment exception only); behavior change in a structural batch belongs in the final behavior/fix batch.
- A missing SAD update or change TRD for a major route change blocks when those documents are used.
- An MVP quickstart that fails from a clean environment is not done; SAD–code disagreement blocks until the architect corrects the SAD.
- A failed document review returns to propagation; a rejected acceptance returns to the failing child, ticket, or design; no merge, no code changes, no skipped review.
- Never self-accept.