# T-large Refactor Lane (Feature and Bug)

Shared lane for `../../osp-feature/routes/feature-refactor.md` and
`../../osp-bug/routes/bug-refactor.md`; each route adds its deltas. Worker
order per `../../osp-workflow/dispatch.md`; the PM picks the designer by
content or records a designer waiver in `.osp/plan.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent `K<n>`, size T-large, route refactor | intake | No (P0 notification on a Bug) |
| 2 | problem definition (Feature) / framing + parent Spec (Bug) | pm (worker lead) | Feature: `osp-problem-definition`, parent Spec + PRD, TRD on a major route change. Bug: `osp-bug-framing`, parent Bug Spec from `templates/spec/bug-spec.md`. Requirement commit | framing + requirement commit | Yes, once |
| 3 | refactor discovery | architect | `osp-refactor` Step 1: `## Refactor brief` (12 dimensions, `file:line` evidence, no load-bearing unknown); Serena when available, else file reads + grep | discovery | No |
| 4 | target design | architect or algo-designer | Architecture: `osp-codebase-design` + `osp-architecture-design` + ADR(s) with plain-language summary + SAD/change-level TRD deltas. Algorithm: formal problem, metric, baseline, candidate table + Algorithm Note. Prototype only when paper cannot settle it; one writer | delta | No |
| 5 | behavior baseline | engineer + architect | `osp-integrated-acceptance` baseline mode (`refactor`): `## Behavior baseline` in the Spec; a Bug marks the known defect path | baseline | No |
| 6 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD vs latest decision, ADR summary where those documents exist); no open Blocker/High | design review | No |
| 7 | target decision | client (PM presents) | One-way target ticket; ADR or Algorithm Note accepted; plain-language summary referenced | decision | Yes |
| 8 | structural batches | engineer | `osp-build` implement-spec recipe (`../../osp-build/references/implement-spec.md`) refactor mode: expand -> migrate -> contract on the parent branch; baseline green after every batch (Bug: except the known defect path) | per batch | No |
| 9 | behavior/fix tickets | engineer | `osp-tickets` plans the final tickets: Feature behavior criteria cluster into tickets; a single-root-cause Bug fix stays one batch; each ticket runs `osp-build` TDD (Feature RED -> GREEN; Bug RED -> root cause -> fix -> GREEN, regressions retained) | behavior review | No |
| 10 | verify + review | engineer (verify); reviewer (review) | Baseline verify + behavior/fix evidence; `osp-code-review` refactor lens for structural batches, full review for behavior/fix tickets | verify + review | No |
| 11 | propagation + post-propagation review | architect or algo-designer (propagate); reviewer (doc review) | `osp-propagate`: change-level TRD / SAD views + decision log / ADR links / docs index; `osp-doc-review` second verdict | propagation + design review | No |
| 12 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` refactor mode + `osp-pr` merge recipe (`../../osp-pr/references/merge.md`): ticket set, baseline verify, structure goal, behavior/fix evidence, one merge+accept ticket | integrated acceptance + merge | Yes |
| 13 | writeback + close | pm / reviewer; router closes | Parent done gate | done | No |

Commit flow per `../../osp-workflow/delivery-git.md`: requirement artifact at
stage 2; architecture documents join the post-review batch.

## Lane invariants

- **One parent branch**: No child Ks; one parent Spec, one branch
  (`feat/K<n>-<slug>` or `fix/K<n>-<slug>`), one merge; a scope change returns
  to problem definition.
- **Behavior boundary**: only the final behavior/fix tickets change observable
  behavior; no structural batch hides a behavior change; a Bug regression stays.
- Run `python scripts/osp_sad_check.py` only when the SAD version pair moves.
- A standalone refactor is absorbed by this lane; a public API/schema/data
  change is a Feature or Bug whose delivery includes the target design stage.

## Refs

- Protocol: `../../osp-workflow/protocol.md`; dispatch:
  `../../osp-workflow/dispatch.md`; refactor method: `../SKILL.md`
- Baseline: `../../osp-integrated-acceptance/references/baseline.md`;
  acceptance: `../../osp-integrated-acceptance/SKILL.md`; decomposition:
  `../../osp-tickets/SKILL.md`