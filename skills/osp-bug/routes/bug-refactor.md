# Bug Refactor Lane — T-large

This route is loaded by `osp-bug` after triage. A T-large Bug uses the refactor
method: clarify the refactor content, record the behavior contract and the
failing signature, reach a structural target in batches, then land the defect
fix as the final fix tickets (`osp-tickets`). Shared gates live in
`../../osp-workflow/protocol.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent Bug `K<n>`, size T-large, severity | intake | P0 notification |
| 2 | framing + parent Spec | pm (worker lead) + client | `osp-bug-framing`; parent Bug Spec from `templates/spec/bug-spec.md`; requirement commit | framing + requirement commit | Yes, once |
| 3 | refactor discovery | architect | `osp-refactor` Step 1: impact analysis, target-area map, callers, data flow, tests, `file:line` evidence, `## Refactor brief`; Serena when available, else file reads + grep | discovery | No |
| 4 | target design | architect or algo-designer | Architecture content: `osp-codebase-design` + `osp-architecture-design` + ADR(s) with plain-language summary + SAD/change-TRD deltas. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. `osp-prototype` only when a question cannot be settled on paper | delta | No |
| 5 | behavior baseline | engineer + architect | `osp-baseline` mode `refactor`: `## Behavior baseline`; the defect path is marked as the known failing signature | baseline | No |
| 6 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD or Algorithm Note consistency where those documents exist) | design review | No |
| 7 | target decision | client (PM presents) | One-way target ticket; ADR or Algorithm Note accepted; plain-language summary referenced | decision | Yes |
| 8 | structural batches | engineer | `osp-implement-spec` refactor mode: expand -> migrate -> contract tickets on the parent branch; the baseline stays green except the known defect path | per batch | No |
| 9 | fix tickets | engineer | `osp-tickets` plans the fix: a single-root-cause fix stays one batch; independently clustering criteria become multiple fix tickets, each `osp-build` TDD RED -> root cause -> fix -> GREEN regression; the regressions stay; the fix lands last | fix review | No |
| 10 | verify | engineer | Baseline verify + regression evidence | verify | No |
| 11 | review | reviewer | `osp-code-review` refactor lens for structural batches; full review for the fix tickets | review | No |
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

## Lane rules

The T-large evidence chain and lane gates are owned by
`../../osp-workflow/protocol.md` ("T-large refactor lane gates"). Bug-specific
rules:

- `## Refactor brief` records the impact analysis and all 12 dimensions with
  `file:line` evidence and no load-bearing unknown; the Serena path or fallback
  is recorded.
- The known defect path is marked in `## Behavior baseline`; the baseline stays
  green except that path.
- The fix tickets land last and are reviewed as behavior changes; the
  regressions stay. `osp-tickets` (`../../osp-tickets/SKILL.md`) decides the
  ticket count; a single-root-cause fix stays one batch.
- P0 containment: when `main` is already red, a containment revert or
  fix-forward may merge without RED for the revert itself; re-landing requires
  RED -> GREEN, and review/acceptance are never skipped
  (`../../osp-workflow/protocol.md`).
- New user-visible behavior is a `Feature child` (`parent=K<bug>`, `blocked_by`
  the scope-change framing decision), not a child Bug. A root cause that
  reveals a different invariant or module boundary returns to target design.
- `No child Ks`: one parent Spec, one parent branch (`fix/K<n>-<slug>`), one
  merge.

## Route checklist

- [ ] Triage recorded T-large, severity, the refactor lane, budget, links, and
      capabilities.
- [ ] The parent Bug Spec holds the root cause, behavior contract, and
      acceptance criteria; `osp-bug-framing` recorded the expectation source.
- [ ] `## Refactor brief` records the impact analysis, 12 dimensions,
      `file:line` evidence, no load-bearing unknown, and the Serena path or
      fallback.
- [ ] The designer choice or waiver is recorded; the target design, ADR/Note
      summary, and SAD/change-TRD deltas exist with one writer.
- [ ] `## Behavior baseline` records the known defect path;
      `osp-doc-review` has no open Blocker/High before the target decision.
- [ ] The client decided the one-way target; structural batches keep the
      baseline green except the defect path; each fix ticket has RED, root
      cause, GREEN, and the retained regression; a single-root-cause fix stayed
      one batch.
- [ ] Verify evidence and the reviewer verdict are recorded; propagation and the
      post-propagation review completed; integrated acceptance recorded one
      merge+accept ticket; no child Ks or per-batch merge.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Refactor method: `../../osp-refactor/SKILL.md`
- Baseline: `../../osp-integrated-acceptance/references/osp-baseline.md`
- Integrated acceptance: `../../osp-integrated-acceptance/SKILL.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
