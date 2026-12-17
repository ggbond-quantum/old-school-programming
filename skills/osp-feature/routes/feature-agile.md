# Feature Agile Lane — T-small and T-medium

Route loaded by `osp-feature` after triage. Stage facts live only in the tables;
shared contracts: `../../osp-workflow/protocol.md`, `review.md`,
`delivery-git.md`; dispatch: `../../osp-dispatch/SKILL.md`; size rubric:
`../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-small, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition` compressed mode; `docs/specs/<date>-<slug>.md`; requirement commit | framing + requirement commit | No (batched) |
| 3 | implement | engineer | `osp-build` (one-shot allowed, TDD loop); files and evidence to the PM | review baseline | No |
| 4 | review | reviewer | `## Review` in the Spec + worklog; reviews the worktree before commit | review | No |
| 5 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 6 | writeback + close | pm / reviewer; router closes | Docs index, worklog, Spec criteria checked, board `done` | done | No |

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-medium, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; PRD, TRD on a major route change, Spec (framing baseline); requirement commit | requirement commit + framing tickets | Yes |
| 3 | design deltas + document convergence | pm (PRD phase via osp-prd), then architect or algo-designer (PM-dispatched) | Architecture: `osp-codebase-design` domain-modeling recipe -> `osp-architecture-design` + SAD/change-TRD deltas; downstream consequences to the change TRD `## Downstream deltas`. Algorithm: formal problem, metric, baseline, candidate table + Algorithm Note. One pass per document; one review covers all | design deltas recorded; convergence | One-way doors only |
| 4 | decomposition | pm (worker lead) | `osp-tickets`: slice into sequential slice Specs (Slice delivery, `slice_of: K<n>`) or record "no slice"; decision in `.osp/plan.md` | decomposition recorded | No |
| 5 | implement | engineer (PM-dispatched) | `osp-build` (full plan if over the threshold, TDD loop); one handoff per slice; files and evidence to the PM | review baseline | No |
| 6 | review | reviewer (conditional) | `## Review` + worklog; reviews the worktree before commit | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | pm / reviewer; router closes | Docs index, worklog, board `done` | done | No |

## Lane rules

- Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`;
  the PM chooses by content. T-small and a no-design T-medium record the
  designer waiver in `.osp/plan.md`; a product-scope or architecture touch
  re-grades at the next boundary.
- `osp-tickets` runs between design convergence and implement; sliced work
  uses Slice delivery, never a new branch, worktree, or merge rule.
- Roundtable: on a real requirement or scope conflict the worker lead proposes
  one (`../../osp-workflow/roundtable.md`); the user decides; never a gate.

## Slice delivery (slice_of: K<n>)

A slice Spec or plan carries `slice_of: K<n>` in item-branch mode
(`../../osp-workflow/delivery-git.md`); project verification runs after the
slice and the item returns to `review`.

## Route checklist

- [ ] Stage 2 requirement commit exists before design; framing gate recorded.
- [ ] T-small records the designer waiver; T-medium ran one convergence pass
      per document and recorded the `osp-tickets` slice-or-no-slice decision.
- [ ] Merge+accept, writeback, and done gate passed per protocol; no server,
      database, console, or CLI was started.

## Refs

- Entry: `../SKILL.md`; decomposition: `../../osp-tickets/SKILL.md`; attention
  tickets: `/osp-attention`