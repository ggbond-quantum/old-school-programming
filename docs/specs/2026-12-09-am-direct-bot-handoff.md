---
id: spec-2026-12-09-am-direct-bot-handoff
type: spec
work_item: K91
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-09
severity: P1
size: T-medium
size_history: none
---

# Spec: Bug — direct mode hands off to the owning bot and stops on failure

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-09
- Status: active
- Traces to: direct-mode contract in `skills/osp-workflow/protocol.md`; client confirmation (2026-12-09)
- Severity: P1
- Size: T-medium

## Observed vs expected

- Observed: in `direct` mode the AM starts a worker instead of handing the next
  stage to the owning role's bot; when waking that bot fails, it does not stop
  and instead starts a worker to continue.
- Expected: in `direct` mode the AM delivers every stage handoff to the owning
  role's Orca bot with `orca orchestration send --to bot:<name> --type handoff
  --item K<n> --chat new --subject ... --body-file <brief> --json`. It never
  starts a worker, runs the stage itself, or falls back to L0 as a substitute.
  If the bot cannot be resolved or the handoff is not delivered, the AM marks the
  item `blocked`, records the failure, and reports to the client.
- Expectation source: the client confirmed the intended direct-mode behavior on
  2026-12-09; the clarification lands in the AM role, `osp-dispatch`, the
  workflow core, and `protocol.md`.

## Impact

AM dispatch and stage handoff only; no data, schema, or public interface. A
wrong AM fallback can duplicate work, bypass the owning role, and hide a broken
bot route.

## Reproduction (RED)

`tests/test_osp_am_direct_bot_handoff.py` asserts the missing contract. On
commit `cc0eccb` it fails 5/5: the AM role and dispatch skill contain no
`--to bot:` / `--type handoff` handoff rule, no stop-on-failure rule, and
`osp-dispatch` still presents `worker-start` as the only L1 path with an L0
fallback.

```
uv run pytest -q tests/test_osp_am_direct_bot_handoff.py
FFFFF                                                                    [100%]
5 failed
```

## Root cause

- `roles/am/SKILL.md:79-91` — the Dispatch step names only
  `/osp-dispatch` + `worker-start`; it has no direct-mode bot-handoff branch.
- `skills/osp-dispatch/SKILL.md:169-172` — Recovery says to run sequentially
  when Orca is unavailable, which reads as permission to substitute a worker or
  self-execution.
- `skills/osp-workflow/protocol.md:403-409` — Stage handoff names the AM
  `@` message but not bot delivery, bot resolution, or a stop rule.
- Why tests missed it: the existing tests pin worker dispatch (K89/K90) and
  never distinguish a direct-mode bot handoff from a worker dispatch.

## Fix scope

- `roles/am/SKILL.md`
- `skills/osp-dispatch/SKILL.md`
- `skills/osp-workflow/SKILL.md`
- `skills/osp-workflow/protocol.md`
- `tests/test_osp_am_direct_bot_handoff.py`

## Regression (GREEN)

`uv run pytest -q tests/test_osp_am_direct_bot_handoff.py` -> 5 passed. Full
suite: 370 passed, 2 skipped; docs index 190 entries OK; SAD 0.3.6 OK.

## Acceptance criteria

- [x] The AM role states that `direct` mode hands off to the owning role's bot
      with `orca orchestration send --to bot:<name> --type handoff --item K<n>
      --chat new --subject ... --body-file <brief> --json`, resolved from
      `orca bot list` (evidence: role text and regression test).
- [x] A role with no reachable bot records `ROUTING_GAP` and stops; it is never
      replaced by a worker.
- [x] A failed handoff (non-zero exit, no delivered receipt, or an unreachable
      bot after at most one transient retry) marks the item `blocked`, records
      the failure, and reports to the client; no `worker-start`, no L0
      sequential fallback, and no self-execution.
- [x] `osp-dispatch` refuses to use a worker as a substitute for a direct-mode
      bot handoff and scopes its L0 recovery to non-direct routes.
- [x] `protocol.md` and the workflow core state the same direct-mode handoff and
      stop rule.
- [x] The regression test fails before the fix and passes after; the full suite
      passes.
- [x] No unrelated files changed.

## Review

Reviewer PASS on branch `fix/K91-am-direct-bot-handoff` (27728be, fcf3ce6,
0e6d6ef). RED 5 failed on `cc0eccb`; GREEN 5 passed; full suite 370 passed,
2 skipped. Two Low findings fixed in the revision: the `worker-start` write-back
is scoped to L1 worker dispatch, and the dispatch skill now states the no-bot
`ROUTING_GAP` stop explicitly.

## Write-back check

- [x] No new architectural decision; this restores the direct-mode contract.
- [x] The expectation was documented in `protocol.md`; the fix adds the missing
      delivery and stop mechanics.
- [x] Project structure unchanged; no digest refresh required.
