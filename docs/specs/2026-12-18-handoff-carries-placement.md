---
id: spec-2026-12-18-handoff-carries-placement
type: spec
work_item: K143
status: active
supersedes: null
owner: pm
created: 2026-12-18
severity: P1
size: T-medium
size_history: none
---

# Spec: Bug — Handoff carries placement

- Date: 2026-12-18
- Status: active
- Traces to: [ADR 2026-12-18 handoff carries placement](../adr/2026-12-18-handoff-carries-placement.md)
  (amends [ADR 2026-12-10](../adr/2026-12-10-orca-native-placement.md));
  client confirmed the fix plan
- Severity: P1
- Size: T-medium

## Observed vs expected

- Observed: a bot receiving an Orca handoff runs its shell in the bot's
  default workspace (e.g. `C:\Users\fred\.orca\bots\architect-2`), not the
  item worktree, so every relative dispatch command (`python scripts/...`,
  `.osp/plan.md`) fails.
- Expected: the handoff's brief carries the item worktree's absolute path and
  the receiving role cd-s there before any stage work.
- Expectation source: undocumented premise of ADR 2026-12-10 ("bots bind to
  worktrees"); the clarification lands in the new ADR.

## Impact

Dispatch chain only: `osp-dispatch` skill and execution reference, the brief
builder, the placement checker, `protocol.md` handoffs. No delivery route,
document type, or gate semantics change.

## Reproduction (RED)

2026-12-18, HEAD before the fix:

```
> python osp_brief_head.py --item K143 --role architect ... (no --placement)
- Placement: worktree: set by the dispatching lead      # accepted, no path
> python osp_dispatch_check_head.py --item K143 --root .
  project-dir  fail no `Project dir:` recorded in .osp/plan.md   # no remedy
```

## Root cause

`orca orchestration send` has no worktree/cwd flag (verified against the
installed CLI help), yet the contract never carried placement:
`scripts/osp_brief.py` (old L309) defaulted `--placement` to placeholder
text; the receipt path stayed in the sender's worklog; the self-check
(`osp_dispatch_check.py` old L126) resolved root from cwd and its
wrong-checkout remedy ("switch, or ask") never said where. Tests missed it:
`test_osp_dispatch_placement.py` pinned only receipt/`Project dir:` tokens,
never that the brief carries an actual path.

## Fix scope

`scripts/osp_brief.py` (required `--placement`, absolute existing receipt
path, `## Working directory` section before `## Task`),
`scripts/osp_dispatch_check.py` (root order `--root` → `--worktree` receipt →
`TRAE_PROJECT_DIR` → cwd; remedy hint), `skills/osp-dispatch/SKILL.md`
(cd-first step 0), `skills/osp-dispatch/references/execution.md` (hard rule +
required `--placement`), `skills/osp-workflow/protocol.md` (Handoffs bullet).

## Regression (GREEN)

```
> python scripts/osp_brief.py ... (no --placement)
REFUSED: brief needs --placement <receipt-path> ... ; exit 1
> python scripts/osp_brief.py ... --placement E:/Projects/old-school-programming
## Working directory
  ... Run `cd "E:/Projects/old-school-programming"` FIRST, ...
```

`tests/test_osp_brief.py` (3 refusals + section order),
`tests/test_osp_dispatch_check.py` (foreign-cwd `--worktree` root; remedy
detail), `tests/test_osp_dispatch_placement.py` (contract tokens).
Full suite: 494 passed, 2 skipped.

## Acceptance criteria

- [x] AC1 `osp_brief.py` refuses missing/relative/nonexistent `--placement`;
      the brief renders `## Working directory` (absolute path + cd-first)
      before `## Task`.
- [x] AC2 `osp_dispatch_check.py` roots from the `--worktree` receipt when
      `--root` is absent; the missing-`plan.md` detail names the cd remedy.
- [x] AC3 SKILL.md Part 1 is cd-first; execution.md carries "placement-less
      dispatch refused" and required `--placement`.
- [x] AC4 `protocol.md` Handoffs: the brief carries the absolute working
      directory for both links.
- [x] AC5 Tests pin AC1–AC4; full `pytest -q` green; no K89/K90 path
      contract restored.

## Review

Independent sub-agent review (2026-12-18): PASS-with-minors. RED failed
before / GREEN passes; tests exercise the root cause; no unrelated files.
All Medium/Low findings (docs-index drift, this template, spec status word,
command-shape and hint inconsistencies, weak assertion) fixed in this item.

## Write-back check

- [x] New architectural decision made? → ADR 2026-12-18 written
- [x] The expectation was undocumented? → the ADR records it
- [ ] Project structure changed? → no (no new directories; digest stands)
