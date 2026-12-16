# Feature Agile Lane — T-small and T-medium

This route is loaded by `osp-feature` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../../osp-workflow/protocol.md`; the size rubric lives in
`../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-small, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition` compressed mode; then `docs/specs/<date>-<slug>.md`; requirement commit | framing + requirement commit | Yes |
| 3 | implement | engineer | `osp-build` (one-shot allowed, TDD loop); files and evidence reported to the PM | review baseline | No |
| 4 | review | reviewer | `## Review` section in the Spec + worklog; reviews the worktree before commit | review | No |
| 5 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 6 | writeback + close | pm / reviewer; router closes | Docs index, worklog, Spec criteria checked, board `done` | done | No |

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-medium, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; PRD, TRD when a major route change appears, and Spec (framing baseline); requirement commit | requirement commit + framing tickets | Yes |
| 3 | design deltas | pm (PRD phase via osp-prd), then architect or algo-designer (PM-dispatched) | Architecture content: the `osp-codebase-design` domain-modeling recipe (`../../osp-codebase-design/references/domain-modeling.md`) -> `osp-codebase-design` -> `osp-architecture-design` + SAD/change-TRD deltas; downstream consequences go to the change TRD `## Downstream deltas`. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. | design deltas recorded | One-way doors only |
| 4 | document convergence | PM; architect or algo-designer finalizes | One pass per document: one Spec pass, one PRD pass, one TRD/SAD or Algorithm Note finalization; one review covers all | convergence | No |
| 5 | decomposition | pm (worker lead) | `osp-tickets`: slice into sequential child Specs (Child delivery, `parent: K<n>`) or record "no slice"; decision recorded in `.osp/plan.md` | decomposition recorded | No |
| 6 | implement | engineer (PM-dispatched) | `osp-build` (full plan if over the threshold, TDD loop); one handoff per slice; files and evidence reported to the PM | review baseline | No |
| 7 | review | reviewer (conditional) | `## Review` section + worklog; reviews the worktree before commit | review | No |
| 8 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 9 | writeback + close | pm / reviewer; router closes | Docs index, worklog, board `done` | done | No |

## Lane rules

- Worker order: PM -> architect or algo-designer (T-medium) -> engineer ->
  reviewer -> PM. The PM chooses by content; T-small and a no-design T-medium
  record the designer waiver in `.osp/plan.md`.
- Framing, merge+accept, and the done gate follow
  `../../osp-workflow/protocol.md`; review depth follows
  `../../osp-workflow/review.md` (the Feature review matrix there decides
  depth); the dispatch budget follows `../../osp-workflow/dispatch.md`; the
  requirement-then-batch commit flow follows `../../osp-workflow/delivery-git.md`.
- T-medium: the PM runs `osp-tickets` (`../../osp-tickets/SKILL.md`) between
  document convergence and implement; sliced work uses the Child delivery
  section below, never a new branch, worktree, or merge rule.
- Roundtable: when framing or design surfaces a real requirement or scope
  conflict, the worker lead proposes one (`../../osp-workflow/roundtable.md`);
  the user decides, and it is never a gate.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>`. Delivery runs `osp-build`
(implement-spec recipe, `../../osp-build/references/implement-spec.md`) in
parent-branch mode (`../../osp-workflow/delivery-git.md`):
commits land on the parent branch in sequence, the Feature's project verification
runs after the child, and no per-child branch or merge is created. The parent
returns to `review`.

## Route checklist

- [ ] Triage recorded type, size, lane, budget, links, and capabilities; `K<n>`
      is `doing` and `.osp/plan.md` mirrors the Spec criteria.
- [ ] The requirement commit exists before design; every batch commit names the
      producing role, exact files, and evidence; no `--no-verify`; no
      out-of-scope files.
- [ ] T-small records the designer waiver; a product-scope or architecture touch
      was re-graded at the next boundary.
- [ ] The framing gate is recorded and the client confirmed the problem; a
      T-medium Spec/PRD is the framing baseline.
- [ ] T-medium ran one convergence pass per document and stayed within the
      per-stage dispatch budget; review followed the Feature matrix.
- [ ] T-medium ran `osp-tickets` before implement; the slice-or-no-slice
      decision is recorded in `.osp/plan.md`.
- [ ] Merge+accept, writeback, docs index, worklog, and the type-aware done gate
      passed per protocol; no server, database, console, or CLI was started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
