---
name: osp-watchdog
description: '[Process & team] The route-lead watchdog duty: check gate health, docs index, front matter, board, attention queue, and the worktree; derive the normal/degraded/frozen circuit; record failures and run the weekly review. Use at dispatch, checkpoints, and session start.'
---

# OSP Watchdog

## Trigger

- Check gate health, docs index, front matter, board, attention queue,
  gate-bypass, or the worktree; run at dispatch, checkpoints, session start,
  or on a weekly-review or cleanup request.
- Not for editing the board or the attention queue; use `osp-board` or
  `osp-attention`.

## Procedure

A **route-lead duty, not a daemon**: light before dispatch, full at
checkpoints, on SessionStart, and on optional Orca ticks (30–60 minutes).
Writes one `Health` row; no dashboard. Run:

```
python scripts/osp_watchdog.py check --json
python scripts/osp_watchdog.py check --write --record-failures
python scripts/osp_watchdog.py check --repair --strict
python scripts/osp_metrics.py weekly
```

`check` exits 0 by default; `--strict` exits 1 on a failed check. `--repair`
rebuilds only the docs index; `--write` replaces only the `Health` row.

### External runner contract

An external runner (Orca automation or an OS scheduler) may invoke

```
python scripts/osp_watchdog.py check --json --strict
```

every 30–60 minutes. The JSON carries the `normal / degraded / frozen`
circuit; exit 1 means a failed check. The runner owns scheduling, retries,
and alerts; the script never self-schedules.

Checks:

| Check | Fail | Warn | Repair |
|---|---|---|---|
| `gate` | a wired hook is missing or not gated | `hook-errors.log` entries; `skip` without a Git repo or OSP hooks | none; P0 |
| `docs_index` | index drifted | index missing | rebuild (`--repair`) |
| `front_matter` | partial OSP front-matter (`id`/`type`, or SAD `type`/`version`/`applies_to`) | documents without OSP front-matter | none |
| `kanban` | a done parent has a non-done child | `doing` stale > 7 days | none |
| `attention` | — | queue > 6, oldest > 48h, ledger fallback | release expired slots |
| `gate_bypass` | — | commits exceed archived requests; `skip` when gate not installed | none; risk ticket |
| `mainline` | — | tracked changes; detached HEAD; `skip` without a Git repo | none |

Opt-in: no Git repo or OSP hooks → `skip` for `gate`/`gate_bypass`, not
`frozen`; no OSP documents → `ok` for `docs_index`; non-OSP front-matter
stays legacy and never fails.

**Circuit:** **frozen** = gate offline, a one-way ticket open > 48h, or two
**confirmed** gate-bypass failures in 7 days — stop dispatching, open a P0
ticket; **degraded** = docs-index drift, queue > 6, ledger fallback, or a
board parent failure — finish in-flight work, no new dispatch; **normal** =
otherwise. Gate-bypass warns for a human audit; confirmed only when a human
records `gate_bypass`. Deterministic repairs (docs index, expired slots) are
done and recorded; other failures open a ticket — never auto-punish or
rewrite history.

**Failure recording:** `--record-failures` appends `.osp/failures.jsonl`
(`ts / class / item / detail / owner / response`), deduplicated per
class+detail per day; classes and first responses come from TRD 06; manual
records use `osp_metrics.py record-failure`; unknown classes are refused.

**Weekly review:** `osp_metrics.py weekly` reports attention, flow, and
quality with the three retro prompts; read-only. A monthly review picks
**one** process change.

**Cleanup and plugin:** `osp_cleanup.py plan` lists generated legacy paths;
`apply` deletes only `.osp/context/graphs/`, `.osp/context/metrics/`,
`build/`, `plugin/`, `role-server.log`, `role-server.pid`, and
`.screenshots/`. Protected paths (`docs/`, `roles/`, worklogs, board, inbox,
state, digest, scripts, tests, skills, templates, rules) are never deleted.
After cleanup, verify in a temp root, then reinstall:

```
python scripts/osp_package.py --out plugin --install --install-root <temp>
python scripts/osp_package.py --out plugin --install
```

Check both manifests and the skill count.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Attention queue: `../osp-attention/SKILL.md`.
- Watchdog ran before dispatch and at the checkpoint; circuit recorded;
  failures carry owner and first response; weekly review ran; cleanup kept
  protected paths; plugin reinstalled.

## Stop

- Stop when the circuit is normal and the `Health` row is written;
  degraded/frozen stops new dispatch and opens the required ticket.
- No built-in daemon or dashboard; an external runner may call
  `check --json --strict`.
- No non-deterministic auto-repair, history rewrite, or silent deletion; no
  deleting protected paths or targets outside the project root.
- A bypass or overreach is a human decision.
- Never self-accept.