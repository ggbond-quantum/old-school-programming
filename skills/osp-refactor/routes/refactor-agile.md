# Refactor Agile Lane — T-small and T-medium

This route is loaded by `osp-refactor` after triage. It handles a
behavior-preserving structural change that does not cross the T-large
threshold. Shared gates live in `../../osp-workflow/protocol.md`; the size
rubric lives in `../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, type `refactor`, size | intake | No |
| 2 | framing + Refactor Spec | pm (worker lead) + architect | eight-section Spec: goal, behavior contract, inventory, target, batch plan, baseline, acceptance, write-back; requirement commit | framing + readiness | T-small batched; T-medium goal |
| 3 | inventory + targeted scan | architect (PM-dispatched) | current structure, callers, coverage, friction points with `file:line` | scan | No |
| 4 | behavior baseline | engineer + architect | `## Behavior baseline` record | baseline | No |
| 5 | target design | architect | target module/seam, deletion test, expand-contract decision | target review | T-medium target checkpoint; T-small batched |
| 6 | execute batches | engineer | `osp-build` or `osp-implement-spec` refactor mode; baseline green after every batch | review baseline + per batch | No |
| 7 | verify | engineer + reviewer | baseline verify, behavior-contract evidence, structure-goal evidence | verify | No |
| 8 | review | reviewer | `osp-code-review` refactor lens + `## Review`; reviews the worktree before commit | review | No |
| 9 | commit + merge + accept | pm commit batch; router + client merge | post-review batch; one merge+accept ticket | commit + merge + accept | T-small 1; T-medium 2 |
| 10 | writeback + close | worker lead / reviewer; router closes | change TRD/SAD/docs index/worklog | done | No |

## Rules

- The eight Spec sections are fixed. A missing behavior contract or batch plan
  means the Spec is not ready.
- The baseline is recorded before the first structural change. A red suite
  blocks the refactor; fix it through a Bug first.
- T-small compresses inventory and target, not the behavior contract or the
  baseline.
- Expand-contract is mandatory for a seam with more than one caller or a widely
  used internal API; a single-caller local refactor may replace directly.
- Tests may move to the new seam, but public-behavior assertions must not
  change. If an assertion must change, the behavior changed: re-triage.
- No drive-by behavior change, defect fix, or new dependency inside the
  refactor.
- Every commit follows the delivery commit flow and worklog protocol: the
  Refactor Spec is the requirement commit; the post-review batch follows.
- No child Ks; a T-medium refactor is one Spec, optionally with tickets.

## Route checklist

- [ ] Triage recorded type `refactor`, size, decision class, budget, links, and
      capabilities.
- [ ] The Refactor Spec has all eight sections; the behavior contract is
      explicit.
- [ ] Inventory carries `file:line` evidence; the target passes the deletion
      test.
- [ ] The baseline is recorded and green before the first change.
- [ ] The batch plan states expand/migrate/contract and the rollback.
- [ ] The refactor lens ran; no behavior change or drive-by fix.
- [ ] The client accepted the target (T-medium) or the batched checkpoint
      (T-small), and the result.
- [ ] Writeback and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Baseline: `../../osp-baseline/SKILL.md`
- Code review: `../../osp-code-review/SKILL.md`
- Refactor Spec template: `templates/spec/refactor-spec.md`
