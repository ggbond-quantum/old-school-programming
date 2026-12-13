# Feature Refactor Lane — T-large

This route is loaded by `osp-feature` after triage. A T-large Feature delivers
its behavior through the refactor method: clarify the refactor content, record
the existing behavior, reach a structural target in batches, then land the
Feature's behavior as the final batch. Shared gates live in
`../../osp-workflow/protocol.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent work item `K<n>`, size T-large, route refactor | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; parent Spec + PRD; TRD when a major route change appears; requirement commit | requirement commit + framing tickets | Yes |
| 3 | refactor discovery | architect | `osp-refactor` Step 1: target-area map, callers, data flow, tests, `file:line` evidence, impact radius, and `## Refactor brief`; Serena when available, else file reads + grep | discovery | No |
| 4 | target design | architect or algo-designer | Architecture content: `osp-codebase-design` + `osp-architecture-design` + ADR(s) with plain-language summary + SAD/change-level TRD deltas. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. `osp-prototype` only when a question cannot be settled on paper | delta | No |
| 5 | behavior baseline | engineer + architect | `osp-baseline` mode `refactor`: `## Behavior baseline` in the Spec | baseline | No |
| 6 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD or Algorithm Note consistency) | design review | No |
| 7 | target decision | client (PM presents) | One-way target ticket; ADR or Algorithm Note accepted; plain-language summary referenced | decision | Yes |
| 8 | structural batches | engineer | `osp-implement-spec` refactor mode: expand -> migrate -> contract tickets on the parent branch; baseline green after every batch | per batch | No |
| 9 | behavior batch | engineer | The Feature's behavior change as one final batch: `osp-build` TDD RED -> GREEN plus the Spec acceptance criteria; never hidden inside a structural ticket | behavior review | No |
| 10 | verify | engineer | Baseline verify + behavior evidence | verify | No |
| 11 | review | reviewer | `osp-code-review` refactor lens for structural batches; full review for the behavior batch | review | No |
| 12 | propagation | architect or algo-designer | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 13 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 14 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` refactor mode + `osp-merge`: tickets done, baseline verify, structure goal, behavior acceptance, one merge+accept ticket | integrated acceptance + merge | Yes |
| 15 | writeback + close | pm / reviewer; router closes | Parent done gate | done | No |

Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`.
The PM chooses the designer by content: architecture uses `architect`, algorithm
uses `algo-designer`; a target with no design content records the waiver in
`.osp/plan.md`.

The requirement artifact is committed at stage 2. The architecture documents
stay uncommitted in the item worktree and join the delivery post-review batch
after the final code review, before merge.

## Lane gates

| Gate | Artifact | Owner | Rule |
|---|---|---|---|
| discovery | `## Refactor brief` | architect | All 12 dimensions answered; `file:line` evidence; no load-bearing unknown; Serena used when available |
| target design | ADR + SAD/change-TRD deltas, or Algorithm Note | architect or algo-designer | Architecture content uses `osp-codebase-design` + `osp-architecture-design`; algorithm content uses `algo-designer`; one-way target gets an ADR/Note and the client decision |
| baseline | `## Behavior baseline` | engineer + architect | `osp-baseline` records after discovery/target design and before the first structural change; stays green per batch and at acceptance |
| design review | `## Document review` | reviewer | `osp-doc-review` before the target decision and after propagation |
| target decision | one-way target ticket | client (PM presents) | A rejected target returns to design |
| structural batches | expand -> migrate -> contract | engineer | `osp-implement-spec` refactor mode on the parent branch; no per-batch merge |
| behavior batch | RED/GREEN plus acceptance evidence | engineer | The Feature behavior lands last and is reviewed as a behavior change |
| verify | baseline verify + behavior evidence | engineer | The engineer shows the evidence; no self-review |
| review | refactor lens + full behavior review | reviewer | The reviewer returns the verdict to the PM |
| integrated acceptance | tickets + baseline verify + structure goal + behavior acceptance | router + client (PM presents) | `osp-integrated-acceptance` refactor mode + `osp-merge`; one merge+accept ticket |

## Parent and child

- No child Ks. A T-large Feature is one parent Spec, one parent branch
  (`feat/K<n>-<slug>`), and one merge.
- The behavior batch is the only batch that changes observable behavior; the
  structural batches stay behavior-preserving.
- A scope change discovered during the lane returns to problem definition and
  follows the Feature's size path.

## Route checklist

- [ ] Triage recorded T-large, the refactor lane, budget, links, and
      capabilities.
- [ ] The parent Spec exists with the behavior contract and the Feature
      acceptance criteria.
- [ ] `## Refactor brief` records the 12-dimension discovery with `file:line`
      evidence, the impact radius, and no load-bearing unknown; the Serena path
      or fallback is recorded.
- [ ] The PM chose `architect` or `algo-designer` for the target design; a
      no-design target records the waiver.
- [ ] The target design, ADR/Algorithm Note summary, and SAD/change-TRD deltas
      exist; one writer.
- [ ] `## Behavior baseline` is recorded after discovery/target design and
      green before the first structural change.
- [ ] `osp-doc-review` has no open Blocker/High before the target decision.
- [ ] The client decided the one-way target; the PM presented the round; a
      rejected target returned to design.
- [ ] The structural batches follow expand/migrate/contract and keep the
      baseline green.
- [ ] The Feature behavior change is one final batch with RED/GREEN and
      acceptance evidence; no structural ticket hides a behavior change.
- [ ] The engineer showed the verify evidence; the reviewer returned the
      refactor-lens and behavior-batch verdict to the PM.
- [ ] Propagation updated the change TRD (when one exists), SAD views, decision
      log, ADR links, docs index, and module map.
- [ ] Post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded the baseline verify, structure goal,
      behavior acceptance, and one merge+accept ticket; the PM presented it.
- [ ] No child Ks, no per-batch merge, and no server/console/CLI.

## Roundtable

When two or more viable targets remain at target design, the worker lead
proposes a roundtable (`../../osp-workflow/roundtable.md`); the user decides,
and it is never a gate.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Refactor method: `../../osp-refactor/SKILL.md`
- Baseline: `../../osp-integrated-acceptance/references/osp-baseline.md`
- Integrated acceptance: `../../osp-integrated-acceptance/SKILL.md`
- Attention tickets: `/osp-attention`
