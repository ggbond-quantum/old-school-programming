---
name: osp-watchdog
description: 'The front-role watchdog duty: check gate health, docs index, front-matter, board health, attention queue, gate-bypass heuristic, and the worktree; derive the normal/degraded/frozen circuit; record failure classes; run the weekly review; clean generated legacy paths and reinstall the plugin. Use at dispatch, checkpoints, and session start.'
---

# OSP Watchdog

The watchdog is a **front-role duty, not a daemon**. It runs before every
dispatch (light), at every checkpoint (full), on SessionStart, and on optional
Orca automation ticks (30–60 minutes). It writes one `Health` row; it does not
add a dashboard.

## Commands

```
python scripts/osp_watchdog.py check --json
python scripts/osp_watchdog.py check --write --record-failures
python scripts/osp_watchdog.py check --repair --strict
python scripts/osp_metrics.py weekly
python scripts/osp_metrics.py record-failure --class <class> --item K<n> --detail "..."
python scripts/osp_cleanup.py plan
python scripts/osp_cleanup.py apply
```

`check` exits 0 by default so the front-role flow is never broken; `--strict`
exits 1 when a check fails. `--repair` rebuilds only the docs index. `--write`
replaces only the `Health` row.

## External runner contract

The watchdog is a duty, not a daemon, but an external runner (Orca automation
or an OS scheduler) may invoke:

```
python scripts/osp_watchdog.py check --json --strict
```

every 30–60 minutes. The JSON carries the `normal / degraded / frozen` circuit;
exit 1 means a failed check. The runner owns scheduling, retries, and alerts;
the script never self-schedules and adds no dashboard.

## Checks

| Check | Fail | Warn | Repair |
|---|---|---|---|
| `gate` | a hook is missing or not gated | `hook-errors.log` has entries | none; P0 |
| `docs_index` | index missing or drifted | — | rebuild |
| `front_matter` | front-matter misses `id`/`type` | legacy docs without front-matter | none |
| `kanban` | a done parent has a non-done child | `doing` stale > 7 days | none |
| `attention` | — | queue > 6, oldest > 48h, ledger fallback | release expired slots |
| `gate_bypass` | — | commits exceed archived requests (heuristic) | none; risk ticket |
| `mainline` | — | tracked changes; detached HEAD | none |

## Circuit

- **frozen**: gate offline, a one-way ticket open > 48h, or two **confirmed**
  gate-bypass failures in 7 days. Stop dispatching; open a P0 ticket.
- **degraded**: docs-index drift, queue > 6, ledger fallback, or a board parent
  failure. Finish in-flight work; do not start new dispatch.
- **normal**: otherwise.

The gate-bypass check is a heuristic: it warns for a human audit but does not
become a confirmed failure until the human records `gate_bypass`.

Deterministic repairs (docs index, expired slots) are done and recorded.
Non-deterministic failures (bypass, role overreach) open a ticket; never
auto-punish or rewrite history.

## Failure recording

`--record-failures` appends `.osp/failures.jsonl` with
`ts / class / item / detail / owner / response`; the same class and detail on
the same day is not duplicated. Classes and first responses come from TRD 06.
Manual records use `osp_metrics.py record-failure`; unknown classes are refused.

## Weekly review

`osp_metrics.py weekly` reports attention (open tickets, oldest, queue, slots),
flow (status/type counts, done in window, stale doing, worklog entries), and
quality (docs index, gated commits vs archives, bypass suspects, failure
classes). The report ends with the three retro prompts. The weekly review is
read-only; a monthly review picks **one** process change.

## Cleanup and plugin

`osp_cleanup.py plan` lists generated legacy paths; `apply` deletes only
`.osp/context/graphs/`, `.osp/context/metrics/`, `build/`, `plugin/`,
`role-server.log`, `role-server.pid`, and `.screenshots/`. Protected paths
(`docs/`, `roles/`, worklogs, the board, the inbox, the state, the digest,
scripts, tests, skills, templates, rules) are never deleted. The frozen
`.osp/roles.db` needs `--include-frozen-db`.

After cleanup:

```
python scripts/osp_package.py --out plugin --install --install-root <temp>
python scripts/osp_package.py --out plugin --install
```

The first install verifies the package in a temp root; the second reinstalls the
local registry. Check both manifests and the skill count.

## Prohibitions

- No built-in daemon or dashboard; an external runner may call
  `check --json --strict`.
- No non-deterministic auto-repair; no history rewrite; no silent deletion.
- No deleting protected paths or targets outside the project root.
- No self-approval; a bypass or overreach is a human decision.

## Checklist

- [ ] The watchdog ran before dispatch and at the checkpoint.
- [ ] The circuit is recorded; degraded/frozen stops new work.
- [ ] Failure classes are recorded with an owner and first response.
- [ ] The weekly review ran; the retro prompts were answered.
- [ ] Cleanup kept protected paths; the plugin was rebuilt and reinstalled.
