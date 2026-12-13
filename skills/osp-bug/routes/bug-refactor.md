# Bug Refactor Lane — T-large

This route is loaded by `osp-bug` after triage. A T-large Bug uses the refactor
method: clarify the refactor content, record the behavior contract and the
failing signature, reach a structural target in batches, then land the defect
fix as the final batch. Shared gates live in `../../osp-workflow/protocol.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent Bug `K<n>`, size T-large, severity | intake | P0 notification |
| 2 | framing + parent Spec | pm (worker lead) + client | `osp-bug-framing`; parent Bug Spec from `templates/spec/bug-spec.md`; requirement commit | framing + requirement commit | Yes, once |
| 3 | refactor discovery | architect | `osp-refactor` Step 1: impact analysis, target-area map, callers, data flow, tests, `file:line` evidence, `## Refactor brief`; Serena when available, else file reads + grep | discovery | No |
| 4 | target design | architect or algo-designer | Architecture content: `osp-codebase-design` + `osp-architecture-design` + ADR(s) with plain-language summary + SAD/change-TRD deltas. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. `osp-prototype` only when a question cannot be settled on paper | delta | No |
| 5 | behavior baseline | engineer + architect | `osp-baseline` mode `refactor`: `## Behavior baseline`; the defect path is marked as the known failing signature | baseline | No |
| 6 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD or Algorithm Note consistency) | design review | No |
| 7 | target decision | client (PM presents) | One-way target ticket; ADR or Algorithm Note accepted; plain-language summary referenced | decision | Yes |
| 8 | structural batches | engineer | `osp-implement-spec` refactor mode: expand -> migrate -> contract tickets on the parent branch; the baseline stays green except the known defect path | per batch | No |
| 9 | fix batch | engineer | `osp-build` TDD RED -> root cause -> fix -> GREEN regression; the regression stays; the fix is the final batch | fix review | No |
| 10 | verify | engineer | Baseline verify + regression evidence | verify | No |
| 11 | review | reviewer | `osp-code-review` refactor lens for structural batches; full review for the fix batch | review | No |
| 12 | propagation | architect or algo-designer | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 13 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 14 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` refactor mode + `osp-merge`: tickets done, baseline verify, structure goal, observed behavior gone, regression retained, one merge+accept ticket | integrated acceptance + merge | Yes |
| 15 | writeback + close | pm / reviewer; router closes | Parent done gate | done | No |

Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`.
The PM chooses the designer by content: architecture uses `architect`, algorithm
uses `algo-designer`; a target with no design content records the waiver in
`.osp/plan.md`.

The parent Bug Spec is the requirement commit at stage 2. The architecture
documents stay uncommitted in the item worktree and join the delivery
post-review batch after the final code review, before merge.

## Lane gates

| Gate | Artifact | Owner | Rule |
|---|---|---|---|
| discovery | `## Refactor brief` | architect | Impact analysis and the 12 dimensions answered; `file:line` evidence; no load-bearing unknown; Serena used when available |
| target design | ADR + SAD/change-TRD deltas, or Algorithm Note | architect or algo-designer | Architecture content uses `osp-codebase-design` + `osp-architecture-design`; algorithm content uses `algo-designer`; one-way target gets an ADR/Note and the client decision |
| baseline | `## Behavior baseline` | engineer + architect | `osp-baseline` records after discovery/target design and before the first structural change; the known defect path is marked |
| design review | `## Document review` | reviewer | `osp-doc-review` before the target decision and after propagation |
| target decision | one-way target ticket | client (PM presents) | A rejected target returns to design |
| structural batches | expand -> migrate -> contract | engineer | `osp-implement-spec` refactor mode on the parent branch; no per-batch merge |
| fix batch | RED -> root cause -> GREEN regression | engineer | The fix lands last, is reviewed as a behavior change, and the regression stays |
| verify | baseline verify + regression evidence | engineer | The engineer shows the evidence; no self-review |
| review | refactor lens + full fix review | reviewer | The reviewer returns the verdict to the PM |
| integrated acceptance | tickets + baseline verify + structure goal + fix evidence | router + client (PM presents) | `osp-integrated-acceptance` refactor mode + `osp-merge`; one merge+accept ticket |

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
- [ ] `## Refactor brief` records the impact analysis and 12-dimension
      discovery with `file:line` evidence and no load-bearing unknown; the
      Serena path or fallback is recorded.
- [ ] The PM chose `architect` or `algo-designer` for the target design; a
      no-design target records the waiver.
- [ ] The target design, ADR/Algorithm Note summary, and SAD/change-TRD deltas
      exist; one writer.
- [ ] `## Behavior baseline` exists with the known defect path recorded after
      discovery/target design.
- [ ] `osp-doc-review` has no open Blocker/High before the target decision.
- [ ] The client decided the one-way target; the PM presented the round; a
      rejected target returned to design.
- [ ] The structural batches follow expand/migrate/contract and keep the
      baseline green except the known defect path.
- [ ] The fix batch has RED, root cause, GREEN, and the retained regression.
- [ ] The engineer showed the verify evidence; the reviewer returned the
      refactor-lens and fix-batch verdict to the PM.
- [ ] Propagation updated the change TRD (when one exists), SAD views, decision
      log, ADR links, docs index, and module map.
- [ ] Post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded the baseline verify, structure goal,
      observed behavior gone, regression retained, and one merge+accept ticket;
      the PM presented it.
- [ ] No child Ks, no per-batch merge, and no server/console/CLI.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Refactor method: `../../osp-refactor/SKILL.md`
- Baseline: `../../osp-integrated-acceptance/references/osp-baseline.md`
- Integrated acceptance: `../../osp-integrated-acceptance/SKILL.md`
- Attention tickets: `/osp-attention`
