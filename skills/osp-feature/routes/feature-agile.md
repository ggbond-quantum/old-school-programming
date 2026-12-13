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
| 3 | design deltas | pm (PRD phase via osp-prd), then architect or algo-designer (PM-dispatched) | Architecture content: `osp-domain-modeling` -> `osp-codebase-design` -> `osp-architecture-design` + SAD/change-TRD deltas; downstream consequences go to the change TRD `## Downstream deltas`. Algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note. | design deltas recorded | One-way doors only |
| 4 | document convergence | PM; architect or algo-designer finalizes | One pass per document: one Spec pass, one PRD pass, one TRD/SAD or Algorithm Note finalization; one review covers all | convergence | No |
| 5 | implement | engineer (PM-dispatched) | `osp-build` (full plan if over the threshold, TDD loop); files and evidence reported to the PM | review baseline | No |
| 6 | review | reviewer (conditional) | `## Review` section + worklog; reviews the worktree before commit | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | pm / reviewer; router closes | Docs index, worklog, board `done` | done | No |

## Gates

- Framing: the `osp-problem-definition` repeat is the framing gate; the client
  confirmation and the requirement commit happen before design.
- Roundtable: when framing surfaces a real requirement or scope conflict, the
  worker lead proposes one (`../../osp-workflow/roundtable.md`); the user
  decides, and it is never a gate.
- Worker order: PM -> architect or algo-designer (T-medium) -> engineer ->
  reviewer -> PM; T-small records the designer waiver.
- Design: the PM chooses `architect` for architecture content or
  `algo-designer` for algorithm content; the stage-3 design artifact exists
  before implementation. T-small records the designer waiver in `.osp/plan.md`.
- Review: the Feature review matrix in `../../osp-workflow/protocol.md` decides
  depth; a skipped review records why and is limited to reversible changes.
- Dispatch budget: one initial dispatch and one batched revision per stage; a
  third dispatch needs a named new decision or a client ticket
  (`../../osp-workflow/protocol.md`).
- Commit flow: the requirement artifact is committed first; the worktree is
  reviewed; the PM commits the post-review batch
  (`../../osp-workflow/protocol.md`).
- Merge+accept: one combined ticket; the client approves both; the router
  merges.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>`. Delivery runs `osp-build` or
`osp-implement-spec` in parent-branch mode: commits land on the parent branch in
sequence, the Feature's project verification runs after the child, and no
per-child branch or merge is created. The parent returns to `review`.

## Route checklist (both tiers)

- [ ] Triage recorded type, size, lane, budget, links, and capabilities.
- [ ] `K<n>` is `doing`; `.osp/plan.md` mirrors the Spec criteria.
- [ ] The requirement commit exists before design; every batch commit request
      names the producing role, lists the exact files, and carries evidence; no
      `--no-verify`; no out-of-scope files.
- [ ] T-small: the design specialist was skipped and the waiver is recorded in
      `.osp/plan.md`; a product-scope or architecture touch was re-graded at the
      next boundary (T-large uses the refactor lane).
- [ ] The framing gate is recorded and the client confirmed the problem
      statement; T-medium grill answers are in the shared note before design.
- [ ] T-medium: the stage-2 Spec and PRD are marked as the framing baseline; no
      PRD/Spec edit happened between stage-3 design sub-steps.
- [ ] T-medium: the design deltas were merged into the TRD/SAD by one writer;
      stage 4 ran one convergence pass per document.
- [ ] T-medium: no role received a third dispatch in one stage without a named
      new decision or a client ticket.
- [ ] Review followed the Feature review matrix; a skipped review is recorded
      and reversible.
- [ ] One merge+accept ticket; the client approved both; the router merged.
- [ ] Writeback, docs index, worklog, and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Roundtable triggers: `../../osp-workflow/roundtable.md`
- Size rubric: `../../osp-triage/triage.md`
- Attention tickets: `/osp-attention`
