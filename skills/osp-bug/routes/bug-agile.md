# Bug Agile Lane — T-small and T-medium

This route is loaded by `osp-bug` after triage. Stage facts live only in the
table below; T-small and T-medium differ only where a cell notes it. Shared
gates, Worker order, review depth, and the commit flow are owned by
`../../osp-workflow/protocol.md`, `dispatch.md`, `review.md`, and
`delivery-git.md`. The Bug size rubric lives in `../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, severity, size T-small or T-medium, `.osp/plan.md` metadata | intake | P0 notification |
| 2 | framing + plan/Spec | pm (worker lead) | T-small: `.osp/plan.md` with observed/expected behavior, RED plan, acceptance. T-medium: `osp-bug-framing`; `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`. Requirement commit | framing (+ readiness on T-medium) + requirement commit | No (T-small batched) / Yes, once (T-medium) |
| 3 | implement (TDD loop) | engineer (`osp-build` TDD loop) | RED reproduce (failing test or deterministic script with captured output) -> root cause written in `.osp/plan.md` before GREEN -> fix -> GREEN regression test plus full suite | review baseline | No |
| 4 | review | reviewer | T-small: worklog verdict; reviews the worktree before commit. T-medium: `## Review` plus worklog; deep review only for cross-module/public-interface/security/data-loss | review | No |
| 5 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 6 | writeback + close | pm / reviewer; router closes | Criteria checked, docs index, worklog, board `done` | done | No |

## Lane rules

- Worker order: `PM -> Engineer -> Reviewer -> PM`. A Bug fix has no design
  content; the designer waiver is recorded in `.osp/plan.md`. A root cause that
  touches an invariant or module boundary re-grades to T-large.
- Framing: T-small records the framing, plan, and acceptance in `.osp/plan.md`
  and batches the client confirmation; T-medium runs `osp-bug-framing` and
  confirms once. `osp-problem-definition` runs only when the expectation is
  contested or the scope is ambiguous.
- RED/GREEN: the `osp-build` TDD loop is the instrument. Root cause is written
  before GREEN. An intermittent failure stops this lane and creates a
  diagnostic Experiment child (`parent=K<bug>`), capped at T-medium.
- Fix scope: only the root-cause files, the regression test, and necessary
  writeback. An adjacent defect becomes a new Bug linked `informed_by`; a
  refactor becomes a Feature item.
- Branches: each Bug uses its own `fix/K<n>-<slug>` branch. Up to three T-small
  Bugs in the same subsystem may share one merge+accept checkpoint; each Bug
  keeps its own commits and regression test.
- Batch merge order: dependency order, then regression risk (highest first),
  then item id. Merge one branch at a time; after each merge, `refresh` the
  next branch onto the updated integration head and re-run its regression and
  the suite. A refresh conflict or a `shared file/test surface` splits the
  batch. The batch ticket lists the order and the `base:<sha>` for each branch.
- Scope change: creates a Feature child (`parent=K<bug>`, `blocked_by` the
  scope-change framing decision); the Bug type does not change.
- Duplicate: links `informed_by` the canonical Bug and closes with
  `duplicate-of K<n>`; an invalid report closes with a reason and creates a
  Feature child if a change is wanted.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>` and runs in parent-branch mode
(`../../osp-workflow/delivery-git.md`): `osp-build` commits land on the parent
branch in sequence, the Bug baseline `verify` runs after the child, no
per-child branch or merge is created, and the parent returns to `review`.

## Route checklist

- [ ] The requirement artifact is committed before RED; the designer waiver and
      the expectation source are recorded.
- [ ] RED evidence exists before the fix; root cause is written before GREEN;
      the fix touches only root-cause files, the regression test, and necessary
      writeback.
- [ ] Reviewer evidence check is recorded (the worker lead did not sign it);
      merge+accept and the done gate passed per protocol; no server, database,
      console, or CLI was started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Bug Spec template: `templates/spec/bug-spec.md`
- Framing method: `../../osp-bug-framing/SKILL.md`
- Attention tickets: `/osp-attention`
