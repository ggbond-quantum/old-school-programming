# Feature Refactor Lane — T-large

This route is loaded by `osp-feature` after triage. A T-large Feature delivers
its behavior through the refactor method: clarify the refactor content, record
the existing behavior, reach a structural target in batches, then land the
Feature's behavior as one or more final behavior tickets (`osp-tickets`).
Shared gates live in
`../../osp-workflow/protocol.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent work item `K<n>`, size T-large, route refactor | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; parent Spec + PRD; TRD when a major route change appears; requirement commit | requirement commit + framing tickets | Yes |
| 3 | refactor discovery | architect | `osp-refactor` Step 1: target-area map, callers, data flow, tests, `file:line` evidence, impact radius, and `## Refactor brief`; Serena when available, else file reads + grep | discovery | No |
| 4 | target design | architect or algo-designer | Architecture content: `osp-codebase-design` + `osp-architecture-design` + ADR(s) with plain-language summary + SAD/change-level TRD deltas. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. The `osp-codebase-design` prototype recipe (`../../osp-codebase-design/references/prototype.md`) only when a question cannot be settled on paper | delta | No |
| 5 | behavior baseline | engineer + architect | `osp-integrated-acceptance` baseline mode (`refactor`): `## Behavior baseline` in the Spec | baseline | No |
| 6 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD or Algorithm Note consistency where those documents exist) | design review | No |
| 7 | target decision | client (PM presents) | One-way target ticket; ADR or Algorithm Note accepted; plain-language summary referenced | decision | Yes |
| 8 | structural batches | engineer | `osp-build` implement-spec recipe (`../../osp-build/references/implement-spec.md`) refactor mode: expand -> migrate -> contract tickets on the parent branch; baseline green after every batch | per batch | No |
| 9 | behavior tickets | engineer | The Feature's behavior change as one or more final behavior tickets planned by `osp-tickets`: each runs `osp-build` TDD RED -> GREEN plus its Spec acceptance criteria, baseline green after every ticket; never hidden inside a structural ticket | behavior review | No |
| 10 | verify | engineer | Baseline verify + behavior evidence | verify | No |
| 11 | review | reviewer | `osp-code-review` refactor lens for structural batches; full review for the behavior tickets | review | No |
| 12 | propagation | architect or algo-designer | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 13 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 14 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` refactor mode + the `osp-pr` merge recipe (`../../osp-pr/references/merge.md`): tickets done, baseline verify, structure goal, behavior acceptance, one merge+accept ticket | integrated acceptance + merge | Yes |
| 15 | writeback + close | pm / reviewer; router closes | Parent done gate | done | No |

Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`.
The PM chooses the designer by content: architecture uses `architect`, algorithm
uses `algo-designer`; a target with no design content records the waiver in
`.osp/plan.md`.

The requirement artifact is committed at stage 2. The architecture documents
stay uncommitted in the item worktree and join the delivery post-review batch
after the final code review, before merge.

## T-large refactor lane gates

Feature and Bug T-large use the same evidence chain:

```text
framing -> behavior baseline -> scan -> target design -> design review
     -> target decision -> structural batches (expand/migrate/contract)
     -> behavior/fix tickets -> verify + review -> propagation
     -> post-propagation review -> integrated acceptance -> merge -> writeback -> close
```

- **Baseline**: the `osp-integrated-acceptance` baseline mode (`refactor`)
  records the behavior contract before the first structural change; a Bug lane
  marks the known defect path.
- **Discovery**: `osp-refactor` Step 1 maps the target area, callers, data
  pipelines, tests, and impact radius with `file:line`; it writes
  `## Refactor brief` and records the Serena path or the file-read fallback.
  No discovery, no target design.
- **Target design**: `osp-codebase-design` + `osp-architecture-design`; a
  one-way target gets an ADR and the client decision.
- **Design review**: `osp-doc-review` checks the durable documents in scope; when
  the project uses SAD/ADR, it also checks SAD-vs-latest-decision consistency and
  the ADR plain-language summary; no open Blocker/High.
- **Structural batches**: the `osp-build` implement-spec recipe in refactor
  mode; expand -> migrate
  -> contract on one parent branch; no child Ks; the baseline stays green after
  every batch.
- **Behavior/fix tickets**: `osp-tickets` plans one or more final behavior
  tickets (a single-root-cause Bug fix stays one batch); each uses the
  `osp-build` TDD loop (RED/GREEN) with the baseline green after every ticket;
  a Bug regression stays; no structural batch hides a behavior change.
- **Propagation**: `osp-propagate` updates the change TRD, SAD views/decision
  log, ADR links, docs index, and module map; run
  `python scripts/osp_sad_check.py` only when the SAD version pair moves.
- **Post-propagation review**: `osp-doc-review` again; no open Blocker/High.
- **Integrated acceptance**: `osp-integrated-acceptance` refactor mode checks
  the ticket set, baseline verify, structure goal, and the final behavior/fix
  evidence, then prepares the merge+accept ticket; the `osp-pr` merge recipe merges.
- A standalone behavior-preserving refactor is not a work type; it is absorbed
  by the T-large Feature/Bug refactor lane. A public API/schema/data change is
  a Feature or Bug whose delivery includes the architecture design stage.

## Lane rules

Feature-specific rules:

- `## Refactor brief` answers all 12 dimensions with `file:line` evidence and
  no load-bearing unknown; the Serena path or the file-read fallback is
  recorded.
- The target design is missing when the ADR/Algorithm Note, its plain-language
  summary, or the SAD/change-TRD deltas are absent; one writer.
- `## Behavior baseline` is recorded after discovery and target design, stays
  green per structural batch, and is verified before acceptance.
- Only the behavior tickets change observable behavior; structural batches
  stay behavior-preserving. `osp-tickets` (`../../osp-tickets/SKILL.md`) plans
  one or more behavior tickets when criteria cluster independently; a single
  cluster stays one ticket.
- No child Ks: one parent Spec, one parent branch (`feat/K<n>-<slug>`), one
  merge. A scope change returns to problem definition.
- When two or more viable targets remain at target design, the worker lead
  proposes a roundtable (`../../osp-workflow/roundtable.md`); the user decides,
  and it is never a gate.

## Route checklist

- [ ] Triage recorded T-large, the refactor lane, budget, links, and
      capabilities.
- [ ] The parent Spec holds the behavior contract and acceptance criteria.
- [ ] `## Refactor brief` records the 12-dimension discovery, impact radius,
      `file:line` evidence, no load-bearing unknown, and the Serena path or
      fallback.
- [ ] The designer choice or waiver is recorded; the target design, ADR/Note
      summary, and SAD/change-TRD deltas exist with one writer.
- [ ] `## Behavior baseline` is green before the first structural change;
      `osp-doc-review` has no open Blocker/High before the target decision.
- [ ] The client decided the one-way target; structural batches follow
      expand/migrate/contract; the behavior change lands as the `osp-tickets`
      behavior tickets, each RED/GREEN with the baseline green.
- [ ] Verify evidence and the reviewer verdict are recorded; propagation and the
      post-propagation review completed; integrated acceptance recorded one
      merge+accept ticket; no child Ks or per-batch merge.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Refactor method: `../../osp-refactor/SKILL.md`
- Baseline: `../../osp-integrated-acceptance/references/baseline.md`
- Integrated acceptance: `../../osp-integrated-acceptance/SKILL.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
