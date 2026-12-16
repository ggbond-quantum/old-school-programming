# Feature Agile Lane — T-small and T-medium

This route is loaded by `osp-feature` after triage. Stage facts live only in
the tables below; shared gates, Worker order, review depth, dispatch budget,
and the requirement-then-batch commit flow are owned by
`../../osp-workflow/protocol.md`, `dispatch.md`, `review.md`, and
`delivery-git.md`. The size rubric lives in `../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-small, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition` compressed mode; then `docs/specs/<date>-<slug>.md`; requirement commit | framing + requirement commit | No (batched) |
| 3 | implement | engineer | `osp-build` (one-shot allowed, TDD loop); files and evidence reported to the PM | review baseline | No |
| 4 | review | reviewer | `## Review` section in the Spec + worklog; reviews the worktree before commit | review | No |
| 5 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 6 | writeback + close | pm / reviewer; router closes | Docs index, worklog, Spec criteria checked, board `done` | done | No |

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-medium, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; PRD, TRD when a major route change appears, and Spec (framing baseline); requirement commit | requirement commit + framing tickets | Yes |
| 3 | design deltas + document convergence | pm (PRD phase via osp-prd), then architect or algo-designer (PM-dispatched) | Architecture content: the `osp-codebase-design` domain-modeling recipe (`../../osp-codebase-design/references/domain-modeling.md`) -> `osp-codebase-design` -> `osp-architecture-design` + SAD/change-TRD deltas; downstream consequences go to the change TRD `## Downstream deltas`. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. One pass per document: one Spec pass, one PRD pass, one TRD/SAD or Algorithm Note finalization; one review covers all. | design deltas recorded; convergence | One-way doors only |
| 4 | decomposition | pm (worker lead) | `osp-tickets`: slice into sequential child Specs (Child delivery, `parent: K<n>`) or record "no slice"; decision recorded in `.osp/plan.md` | decomposition recorded | No |
| 5 | implement | engineer (PM-dispatched) | `osp-build` (full plan if over the threshold, TDD loop); one handoff per slice; files and evidence reported to the PM | review baseline | No |
| 6 | review | reviewer (conditional) | `## Review` section + worklog; reviews the worktree before commit | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | pm / reviewer; router closes | Docs index, worklog, board `done` | done | No |

## Lane rules

- Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`.
  The PM chooses by content; T-small and a no-design T-medium record the
  designer waiver in `.osp/plan.md`, and a product-scope or architecture touch
  re-grades at the next boundary.
- Decomposition: the PM runs `osp-tickets` (`../../osp-tickets/SKILL.md`)
  between design convergence and implement; sliced work uses Child delivery,
  never a new branch, worktree, or merge rule.
- Roundtable: when framing or design surfaces a real requirement or scope
  conflict, the worker lead proposes one (`../../osp-workflow/roundtable.md`);
  the user decides, and it is never a gate.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>` and runs in parent-branch mode
(`../../osp-workflow/delivery-git.md`): `osp-build` commits land on the parent
branch in sequence, the Feature's project verification runs after the child,
no per-child branch or merge is created, and the parent returns to `review`.

## Route checklist

- [ ] The stage 2 requirement commit exists before design; the framing gate is
      recorded (T-medium Spec/PRD is the framing baseline).
- [ ] T-small records the designer waiver; T-medium ran one convergence pass per
      document and recorded the `osp-tickets` slice-or-no-slice decision before
      implement.
- [ ] Merge+accept, writeback, and the done gate passed per protocol; no
      server, database, console, or CLI was started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
