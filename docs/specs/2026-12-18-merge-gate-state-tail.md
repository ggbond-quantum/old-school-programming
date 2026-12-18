---
id: spec-2026-12-18-merge-gate-state-tail
type: spec
work_item: K144
status: active
supersedes: null
owner: pm
created: 2026-12-18
severity: P1
size: T-small
size_history: none
---

# Spec: Bug — Merge gate rejects a legitimate state-fold tail

- Date: 2026-12-18
- Status: active
- Traces to: commit-gate worklog timing (`skills/osp-workflow/delivery-git.md`)
- Severity: P1
- Size: T-small

## Observed vs expected

- Observed: `osp_merge_gate.py check` refuses any non-merge commit after the
  evidenced commit, but the commit gate's post-commit derivation always
  dirties `.osp/kanban.md` + one worklog after the final batch commit — so
  the branch can never be simultaneously clean, head-evidenced, and
  ticket-ready (K143 hit this: head `87dfcbd` is an `.osp`-only state fold
  after evidenced `5c7fa7c`).
- Expected: trailing `.osp/`-only state-fold commits are accepted; any
  content commit after the evidenced commit still refuses.
- Expectation source: delivery-git.md "derived records ride in the next
  .osp batch" — the fold is that ride; the gate contradicts it.

## Impact

Merge gate only (`scripts/osp_merge_gate.py` check path). No commit-gate,
branch-model, or ticket-flow change.

## Reproduction (RED)

2026-12-18, branch fix/K143-handoff-carries-placement:

```
> osp_merge_gate.py check --item K143 --commit 87dfcbd ...
REFUSED: no worklog evidence for commit 87dfcbd
> osp_merge_gate.py check --item K143 --commit 5c7fa7c ...
REFUSED: branch ... has 1 non-merge commit(s) after the evidenced commit: 87dfcbd
```

## Root cause

`scripts/osp_merge_gate.py` L167-182 refuses every commit after the
evidenced one, ignoring that `osp_commit_gate.derive_delivery` (L189-228)
always appends a worklog line + done note post-commit; the only way to a
clean tree is an item-less `.osp`-only fold commit, which the gate then
rejects.

## Fix scope

`scripts/osp_merge_gate.py`: after-commits are allowed when every changed
path of each is under `.osp/` (state folds); anything else keeps the current
refusal. `skills/osp-pr/references/merge.md`: one sentence stating the rule.

## Regression (GREEN)

`tests/test_osp_merge_gate.py`: an `.osp`-only trailing commit passes the
ahead/commit checks; a content trailing commit still refuses. Full suite
green.

## Acceptance criteria

- [x] AC1 check() accepts a branch whose post-evidence commits touch only
      `.osp/` paths and still refuses any content commit after the evidenced
      commit.
- [x] AC2 merge.md states the trailing-fold rule.
- [x] AC3 Tests pin AC1; full `pytest -q` green.

## Review

Pending.

## Write-back check

- [ ] New architectural decision? → no (gate mechanics follow the existing
      worklog-timing contract)
- [ ] Expectation undocumented? → merge.md gains the sentence
- [ ] Project structure changed? → no
