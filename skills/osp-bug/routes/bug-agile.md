# Bug Agile Lane — T-small and T-medium

Route loaded by `osp-bug` after triage. Stage facts live only in the table;
T-small and T-medium differ only where a cell notes it. Shared contracts:
`../../osp-workflow/protocol.md`, `review.md`, `delivery-git.md`; dispatch:
`../../osp-dispatch/SKILL.md`; Bug size rubric: `../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, severity, size T-small or T-medium, `.osp/plan.md` metadata | intake | P0 notification |
| 2 | framing + plan/Spec | pm (worker lead) | T-small: `.osp/plan.md` with observed/expected behavior, RED plan, acceptance. T-medium: `osp-bug-framing`; `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`. Requirement commit | framing (+ readiness on T-medium) + requirement commit | No (T-small batched) / Yes, once (T-medium) |
| 3 | implement (TDD loop) | engineer (`osp-build` TDD loop) | RED reproduce (failing test or deterministic script with captured output) -> root cause in `.osp/plan.md` before GREEN -> fix -> GREEN regression test plus full suite | review baseline | No |
| 4 | review | reviewer | T-small: worklog verdict; reviews the worktree before commit. T-medium: `## Review` plus worklog; deep review only for cross-module/public-interface/security/data-loss | review | No |
| 5 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 6 | writeback + close | pm / reviewer; router closes | Criteria checked, docs index, worklog, board `done` | done | No |

## Lane rules

- Worker order: `PM -> Engineer -> Reviewer -> PM`; a Bug fix has no design
  content, so the designer waiver is recorded in `.osp/plan.md`. A root cause
  touching an invariant or module boundary re-grades to T-large.
- `osp-problem-definition` only when the expectation is contested or the scope
  is ambiguous.
- Root cause is written before GREEN. An intermittent failure stops this lane
  and creates a diagnostic Experiment child (`parent=K<bug>`), capped at
  T-medium.
- Fix scope: only the root-cause files, the regression test, and necessary
  writeback; an adjacent defect becomes a new Bug linked `informed_by`, a
  refactor becomes a Feature item.
- Each Bug uses its own `fix/K<n>-<slug>` branch; up to three T-small Bugs in
  one subsystem may share a merge+accept checkpoint, each keeping its own
  commits and regression test.
- Batch merge order: dependency order, then regression risk (highest first),
  then item id. Merge one branch at a time; after each merge, `refresh` the
  next branch onto the updated head and re-run its regression and the suite.
  A refresh conflict or a `shared file/test surface` splits the batch; the
  batch ticket lists the order and each branch's `base:<sha>`.
- Scope change: creates a Feature child (`parent=K<bug>`, `blocked_by` the
  framing decision); the Bug type does not change.
- Duplicate: links `informed_by` the canonical Bug, closes with
  `duplicate-of K<n>`; an invalid report closes with a reason.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>` in parent-branch mode
(`../../osp-workflow/delivery-git.md`); the Bug baseline `verify` runs after
the child and the parent returns to `review`.

## Route checklist

- [ ] The requirement artifact is committed before RED; the designer waiver
      and the expectation source are recorded.
- [ ] RED evidence exists before the fix; root cause written before GREEN;
      the fix stays within the fix scope.
- [ ] Reviewer evidence check recorded (the worker lead did not sign it);
      merge+accept and the done gate passed per protocol; no server, database,
      console, or CLI was started.

## Refs

- Entry: `../SKILL.md`; protocol: `../../osp-workflow/protocol.md`; rubric:
  `../../osp-triage/triage.md`
- Bug Spec template: `templates/spec/bug-spec.md`; framing method:
  `../../osp-bug-framing/SKILL.md`; attention tickets: `/osp-attention`