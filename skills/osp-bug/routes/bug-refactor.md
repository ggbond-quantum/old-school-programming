# Bug Refactor Lane — T-large

This route is loaded by `osp-bug` after triage. A T-large Bug uses the refactor
method: record the behavior contract and the failing signature, reach a
structural target in batches, then land the defect fix as the final batch.
Shared gates live in `../../osp-workflow/protocol.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent Bug `K<n>`, size T-large, severity | intake | P0 notification |
| 2 | framing + parent Spec | pm (worker lead) + client | `osp-bug-framing`; parent Bug Spec from `templates/spec/bug-spec.md`; requirement commit | framing + requirement commit | Yes, once |
| 3 | impact analysis | architect | `osp-architecture-scan` mode `impact`: `.osp/context/scans/K<n>-impact.md` + receipt | impact | No |
| 4 | behavior baseline | engineer + architect | `osp-baseline` mode `refactor`: `## Behavior baseline`; the defect path is marked as the known failing signature | baseline | No |
| 5 | full-repo scan | architect | `osp-architecture-scan` mode `full`: `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 6 | target design | architect | `osp-codebase-design` + `osp-architecture-design`: ADR(s) with plain-language summary + SAD/change-TRD deltas; `osp-prototype` only when a question cannot be settled on paper | delta | No |
| 7 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD consistency) | design review | No |
| 8 | target decision | client | One-way target ticket; ADR accepted; plain-language summary referenced | decision | Yes |
| 9 | structural batches | engineer | `osp-implement-spec` refactor mode: expand -> migrate -> contract tickets on the parent branch; the baseline stays green except the known defect path | per batch | No |
| 10 | fix batch | engineer | `osp-tdd` RED -> root cause -> fix -> GREEN regression; the regression stays; the fix is the final batch | fix review | No |
| 11 | verify + review | engineer + reviewer | Baseline verify + regression evidence + `osp-code-review` refactor lens for structural batches; full review for the fix batch | verify + review | No |
| 12 | propagation | architect | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 13 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 14 | integrated acceptance | router + client | `osp-integrated-acceptance` refactor mode + `osp-merge`: tickets done, baseline verify, structure goal, observed behavior gone, regression retained, one merge+accept ticket | integrated acceptance + merge | Yes |
| 15 | writeback + close | worker lead / reviewer; router closes | Parent done gate | done | No |

The parent Bug Spec is the requirement commit at stage 2. The architecture
documents stay uncommitted in the item worktree and join the delivery
post-review batch after the final code review, before merge.

## Lane gates

| Gate | Artifact | Owner | Rule |
|---|---|---|---|
| impact | `.osp/context/scans/K<n>-impact.md` + receipt | architect | Runs after framing and before the baseline and the full scan |
| baseline | `## Behavior baseline` | engineer + architect | `osp-baseline` records the behavior contract and the known defect path before the first structural change |
| scan | `.osp/context/scans/K<n>-architecture-scan.md` + receipt | architect | `full` mode after impact and before target design |
| target design | ADR + SAD/change-TRD deltas | architect | `osp-codebase-design` + `osp-architecture-design`; one-way target gets an ADR and the client decision |
| design review | `## Document review` | reviewer | `osp-doc-review` before the target decision and after propagation |
| target decision | one-way target ticket | client | A rejected target returns to design |
| structural batches | expand -> migrate -> contract | engineer | `osp-implement-spec` refactor mode on the parent branch; no per-batch merge |
| fix batch | RED -> root cause -> GREEN regression | engineer | The fix lands last, is reviewed as a behavior change, and the regression stays |
| integrated acceptance | tickets + baseline verify + structure goal + fix evidence | router + client | `osp-integrated-acceptance` refactor mode + `osp-merge`; one merge+accept ticket |

## P0 containment

When `main` is already red, a containment revert or fix-forward may merge
without RED for the revert itself. Re-landing the fix still requires RED ->
GREEN, and review/acceptance are never skipped. The full rule lives in
`../../osp-workflow/protocol.md`.

## Parent and child

- No child Ks. A T-large Bug is one parent Spec, one parent branch
  (`fix/K<n>-<slug>`), and one merge.
- The fix batch is the only batch that changes observable behavior; the
  structural batches stay behavior-preserving.
- New user-visible behavior is a Feature child (`parent=K<bug>`, `blocked_by`
  the scope-change framing decision), not a child Bug.
- A root cause that reveals a different invariant or module boundary returns to
  target design.

## Route checklist

- [ ] Triage recorded T-large, severity, the refactor lane, budget, links, and
      capabilities.
- [ ] The parent Bug Spec exists with the root cause, behavior contract, and
      the acceptance criteria.
- [ ] `osp-bug-framing` recorded the expectation source; contested
      expectations went through `osp-problem-definition`.
- [ ] Impact analysis exists with `file:line` evidence.
- [ ] `## Behavior baseline` exists with the known defect path recorded.
- [ ] The full-repo scan artifact exists, cites `file:line`, and has a receipt
      matching HEAD.
- [ ] The target design, ADR summary, and SAD/change-TRD deltas exist; one
      writer.
- [ ] `osp-doc-review` has no open Blocker/High before the target decision.
- [ ] The client decided the one-way target; a rejected target returned to
      design.
- [ ] The structural batches follow expand/migrate/contract and keep the
      baseline green except the known defect path.
- [ ] The fix batch has RED, root cause, GREEN, and the retained regression.
- [ ] The refactor lens and the fix-batch review are recorded.
- [ ] Propagation updated the change TRD (when one exists), SAD views, decision
      log, ADR links, docs index, and module map.
- [ ] Post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded the baseline verify, structure goal,
      observed behavior gone, regression retained, and one merge+accept ticket.
- [ ] No child Ks, no per-batch merge, and no server/console/CLI.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Refactor method: `../../osp-refactor/SKILL.md`
- Scan: `../../osp-architecture-scan/SKILL.md`
- Baseline: `../../osp-integrated-acceptance/references/osp-baseline.md`
- Integrated acceptance: `../../osp-integrated-acceptance/SKILL.md`
- Attention tickets: `/osp-attention`
