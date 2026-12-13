# Bug Agile Lane — T-small and T-medium

This route is loaded by `osp-bug` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../../osp-workflow/protocol.md`; the Bug size rubric lives in
`../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, severity, size T-small, `.osp/plan.md` metadata | intake | P0 notification |
| 2 | framing + plan | pm (worker lead) | `.osp/plan.md` with the observed/expected behavior, RED plan, and acceptance; requirement commit | framing + requirement commit | No (batched) |
| 3 | RED reproduce | engineer (`osp-build` TDD loop) | Failing test or deterministic script with captured output | RED | No |
| 4 | fix | engineer | Code; one-line root cause in `plan.md` | review baseline | No |
| 5 | GREEN | engineer (`osp-build` TDD loop) | Regression test plus full suite | review baseline | No |
| 6 | evidence review | reviewer | Worklog verdict; reviews the worktree before commit | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | pm / reviewer; router closes | Criteria checked, worklog, board `done` | done | No |

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, severity, size T-medium | intake | No |
| 2 | framing + Spec | pm (worker lead) + client | `osp-bug-framing`; `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`; requirement commit | framing + readiness | Yes, once |
| 3 | RED reproduce | engineer (`osp-build` TDD loop) | Failing test or deterministic script with output | review baseline | No |
| 4 | fix | engineer | Code; root cause written before GREEN | review baseline | No |
| 5 | GREEN | engineer (`osp-build` TDD loop) | Regression test plus full suite | review baseline | No |
| 6 | evidence review | reviewer | `## Review` plus worklog; deep review only for cross-module/public-interface/security/data-loss | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client (PM presents) merge | Post-review batch; one combined ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | pm / reviewer; router closes | Docs index, worklog, board `done` | done | No |

## Gates

- Worker order: `PM -> Engineer -> Reviewer -> PM`. A Bug fix has no design
  content; the designer waiver is recorded in `.osp/plan.md`. A root cause that
  touches an invariant or module boundary re-grades to T-large and dispatches
  `architect` or `algo-designer` in the refactor lane.
- Framing: T-small records the framing, plan, and acceptance in `.osp/plan.md`
  and batches the client confirmation; T-medium runs `osp-bug-framing` and
  confirms once. `osp-problem-definition` runs only when the expectation is
  contested or the scope is ambiguous.
- RED/GREEN: the `osp-build` TDD loop is the instrument. An intermittent
  failure stops this lane and creates a diagnostic Experiment child
  (`parent=K<bug>`), capped at T-medium; a T-large diagnosis re-grades the Bug
  to its refactor lane.
- Root cause: written before GREEN. A root cause that points at an invariant or
  a module boundary re-grades the item to T-large at the next boundary.
- Fix scope: only the root-cause files, the regression test, and necessary
  writeback. An adjacent defect becomes a new Bug linked `informed_by`; a
  refactor becomes a separate Feature item.
- Review: evidence check always; the worker lead never signs it; the PM commits
  the batch only after the reviewer's verdict.
- Branches: each Bug uses its own `fix/K<n>-<slug>` branch. Up to three T-small
  Bugs in the same subsystem may share one merge+accept checkpoint; each Bug
  keeps its own commits and regression test.
- Batch merge order: dependency order, then regression risk (highest first),
  then item id. Merge one branch at a time; after each merge, refresh the next
  branch onto the updated integration head and re-run its regression and the
  suite. A refresh conflict or a shared file/test surface splits the batch: the
  later Bug waits for the next checkpoint. The batch ticket lists the order and
  the `base:<sha>` for each branch.
- Scope change: creates a Feature child (`parent=K<bug>`, `blocked_by` the
  scope-change framing decision); the Bug type does not change.
- Duplicate: links `informed_by` the canonical Bug and closes with
  `duplicate-of K<n>`; an invalid report closes with a reason and creates a
  Feature child if a change is wanted.
- Merge+accept: one combined ticket; the client approves both; the router
  merges.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>`. Delivery runs `osp-build` or
`osp-implement-spec` in parent-branch mode: commits land on the parent branch in
sequence, the Bug baseline `verify` runs after the child, and no per-child
branch or merge is created. The parent returns to `review`.

## Route checklist (both tiers)

- [ ] Triage recorded type, severity, size, lane, budget, links, and
      capabilities.
- [ ] `K<n>` is `doing`; `.osp/plan.md` mirrors the criteria.
- [ ] The requirement artifact (`.osp/plan.md` or the Bug Spec) is committed
      before RED; the designer waiver is recorded.
- [ ] Framing records the expectation source, not just the symptom.
- [ ] RED evidence exists before the fix; the failing output is in the worklog
      and the post-review batch evidence.
- [ ] Root cause is written before GREEN.
- [ ] The fix touches only the root-cause files, the regression test, and
      necessary writeback; adjacent defects are new items.
- [ ] Reviewer evidence check is recorded; the worker lead did not sign it.
- [ ] One merge+accept ticket; the client approved both; the router merged.
- [ ] Writeback, docs index, worklog, and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Bug Spec template: `templates/spec/bug-spec.md`
- T-large lane: `bug-refactor.md`
- Framing method: `../../osp-bug-framing/SKILL.md`
- Attention tickets: `/osp-attention`
