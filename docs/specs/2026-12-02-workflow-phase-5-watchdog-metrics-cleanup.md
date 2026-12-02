---
id: spec-2026-12-02-workflow-phase-5-watchdog-metrics-cleanup
type: spec
work_item: K46
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Workflow Phase 5 — Watchdog, Metrics, and Cleanup

- Date: 2026-12-02
- Status: draft
- traces_to: TRD [06 Failure Handling and Watchdog](../trd/2026-12-02-super-agent-workflow/06-failure-handling-and-watchdog.md),
  [07 Metrics and Rollout](../trd/2026-12-02-super-agent-workflow/07-metrics-rollout-and-out-of-scope.md)
- Tech refs: TRD 05 file contracts

## Background

Phases 1–4 built the file contracts, the AM and attention protocol, L1 execution,
and the Algorithm/Experiment types. Phase 5 makes the system self-checking and
removes the generated legacy paths. The watchdog is an **AM duty, not a daemon**:
it checks gates, state, attention, and work items on a cadence, writes the
`Health` row, records failure classes, and sets the circuit state. A weekly
review summarizes attention, flow, and quality from files. Cleanup removes only
regenerable legacy outputs; the plugin is rebuilt and reinstalled.

## Scope

**In scope**

- `scripts/osp_watchdog.py`: the seven checks from TRD 06, a `normal / degraded /
  frozen` circuit, deterministic repairs, failure recording, and `Health`
  write-back.
- `scripts/osp_metrics.py`: a weekly attention/flow/quality review and a
  `record-failure` event writer.
- `scripts/osp_cleanup.py`: a dry-run/apply cleanup for generated legacy paths
  with protected-path refusals and an explicit frozen-DB opt-in.
- An `osp-watchdog` skill, the AM `WD` menu, and workflow/attention/docs wiring.
- Tests, a real watchdog run, a weekly review, cleanup, and plugin rebuild +
  reinstall evidence.

**Out of scope**

- A background daemon, cron, or Orca automation ticks; the AM runs the checks.
- A dashboard, cross-machine metrics, or agent performance scoring.
- Deleting `docs/`, `roles/`, worklogs, the board, the inbox, or the frozen
  `roles.db` by default.
- Server, database, console, or terminal CLI.
- Changes to the commit, merge, or evidence gates.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Watchdog checks | `scripts/osp_watchdog.py`: gate/hook errors, docs index, front-matter, kanban, attention, gate-bypass heuristic, mainline/worktree; `ok/warn/fail` |
| 2 | Circuit + health | Derive `normal / degraded / frozen`; `--write` updates only the `Health` row; `--repair` rebuilds the docs index; `--strict` exits 1 on a fail |
| 3 | Failure recording | `--record-failures` appends `.osp/failures.jsonl` with class, item, detail, owner, response |
| 4 | Weekly review | `scripts/osp_metrics.py weekly`: attention, flow, quality, failure classes; Markdown + JSON; `record-failure` |
| 5 | Cleanup | `scripts/osp_cleanup.py plan/apply`: generated legacy paths; protected paths refused; `--include-frozen-db` opt-in |
| 6 | Plugin | Rebuild with `scripts/osp_package.py`; install into a temp root for verification, then the real registry |
| 7 | Wiring | `skills/osp-watchdog/SKILL.md`; AM menu `WD`; workflow/attention/docs references |
| 8 | Verification | Run the watchdog, weekly review, cleanup, and plugin build/install; record evidence |

## Contracts

### Watchdog report

`python scripts/osp_watchdog.py check [--root .] [--json] [--write]
[--repair] [--record-failures] [--strict] [--now ISO] [--ledger PATH]
[--inbox PATH]`

Checks (each `ok / warn / fail` with a detail):

| Check | Fail | Warn | Deterministic repair |
|---|---|---|---|
| `gate` | a Git hook is missing or does not call `osp_commit_gate` | `.osp/hook-errors.log` has entries | none; P0 ticket |
| `docs_index` | index missing or drifted | — | rebuild |
| `front_matter` | front-matter exists but misses `id`/`type` | legacy docs without front-matter | none |
| `kanban` | a done parent has a non-done child | `doing` rows stale for more than 7 days | none |
| `attention` | — | queue depth > 6, oldest ticket > 48h, or ledger fallback | release expired slots |
| `gate_bypass` | — | commits in the window exceed archived requests (heuristic, not proof) | none; risk ticket |
| `mainline` | — | tracked changes in the worktree; detached HEAD | none |

Circuit:

- **frozen**: gate offline, a one-way ticket open longer than 48h, or two
  **confirmed** gate-bypass failures recorded in the last 7 days.
- **degraded**: docs-index drift, queue depth > 6, an attention ledger
  fallback, or a board parent failure.
- **normal**: otherwise.

The gate-bypass check itself is a heuristic: it warns for a human audit but is
not recorded as a confirmed failure. Only a human-confirmed `gate_bypass` event
in `.osp/failures.jsonl` counts toward the frozen trigger, because archived
requests do not record commit hashes and the count is not proof.

`--write` replaces only the `Health` row:
`watchdog: <circuit>; <ok> ok / <warn> warn / <fail> fail (<ts>)`.
`--strict` exits 1 when any check fails; the default exits 0 so the AM flow is
never broken. The report is JSON with `ts / circuit / checks / summary`.

### Failure events

`.osp/failures.jsonl` (transient, gitignored) is append-only:

```json
{"ts":"...","class":"docs_index_drift","item":"K<n>","detail":"...","owner":"am","response":"rebuild"}
```

Classes come from TRD 06 (`gate_offline`, `docs_index_drift`,
`missing_front_matter`, `queue_overflow`, `gate_bypass`, `state_mismatch`,
`orphan_item`, `worker_stall`, `worker_lost`, `scope_violation`, `hook_failure`).
`--record-failures` appends one event per failed check; a repeated class with
the same detail on the same day is not duplicated.

### Weekly review

`python scripts/osp_metrics.py weekly [--root .] [--days 7] [--json]
[--ledger PATH] [--inbox PATH]`

Sections:

- **Attention** — open tickets, oldest age, `human_required` count, by type,
  slots used/limit, queue depth.
- **Flow** — work items by status and type, done in the window, stale `doing`.
- **Quality** — docs-index status, gate archives in the window, gate-bypass
  suspects, failure classes in the window.
- **Retro prompts** — three questions per the TRD (touch budget, rework,
  overrides), answered from the counts; no invented score.

`python scripts/osp_metrics.py record-failure --class <class> [--item K<n>]
[--detail ...] [--owner <role>] [--response ...]` appends the failure event.
The weekly review is read-only.

### Cleanup

`python scripts/osp_cleanup.py plan|apply [--root .] [--include-frozen-db]
[--json]`

Generated paths (delete on `apply`): `.osp/context/graphs/`,
`.osp/context/metrics/`, `build/`, `plugin/`, `.osp/role-server.log`,
`.osp/role-server.pid`, `.screenshots/`.
Frozen legacy data: `.osp/roles.db`, `-wal`, `-shm` only with
`--include-frozen-db`.
Protected and never deleted: `docs/`, `roles/`, `.osp/roles/`,
`.osp/kanban.md`, `.osp/inbox.jsonl`, `.osp/state.md`, `.osp/plan.md`,
`.osp/context/architecture.md`, `git-summary.md`, `receipt.json`, `scripts/`,
`tests/`, `skills/`, `templates/`, `rules/`, `.git/`, `.trae/`.
The tool refuses a target outside the root or on the protected list. `plan` is
the default and deletes nothing.

### Plugin

After cleanup:

```
python scripts/osp_package.py --out plugin --install --install-root <temp>
python scripts/osp_package.py --out plugin --install
```

The first install verifies the built tree in a temp root; the second reinstalls
the real local registry. The verification checks the skill count and both
manifests (`.trae-plugin/plugin.json`, `.claude-plugin/plugin.json`).

## Acceptance criteria

- [x] `scripts/osp_watchdog.py` runs all seven checks and emits the JSON report; `ok/warn/fail`, `--write`, `--repair`, `--record-failures`, and `--strict` are tested.
- [x] The circuit is `normal/degraded/frozen` with the defined triggers; tests cover gate offline, docs drift, queue > 6, and two confirmed bypasses.
- [x] `--write` changes only the `Health` row and preserves the other state rows.
- [x] `scripts/osp_metrics.py weekly` produces Markdown and JSON with attention, flow, quality, and failure-class counts; tests pass.
- [x] `record-failure` appends the documented event shape and rejects an unknown class.
- [x] `scripts/osp_cleanup.py` plan lists generated paths and deletes nothing; apply removes only generated paths; protected paths and outside-root targets are refused; the frozen DB needs `--include-frozen-db`.
- [x] `skills/osp-watchdog/SKILL.md` exists with valid frontmatter; the AM exposes `WD`; `osp-workflow` and `osp-attention` reference the watchdog and weekly review.
- [x] `docs/README.md` documents the watchdog cadence, circuit, metrics, cleanup, and plugin reinstall.
- [x] `uv run pytest -q` is green; tests never write the real `~/.osp/attention.jsonl` or the real plugin registry.
- [x] A real watchdog run, weekly review, cleanup, and plugin rebuild + reinstall are recorded with evidence.
- [x] The state stays in OBSERVING; no hook or gate behavior changes; the watchdog is not a daemon.

## Test plan

- `tests/test_osp_watchdog.py`: each check, circuit transitions, health write,
  repair, failure recording, strict exit, JSON shape.
- `tests/test_osp_metrics.py`: weekly counts, failure classes, record-failure,
  unknown class refusal, JSON/Markdown.
- `tests/test_osp_cleanup.py`: plan vs apply, protected paths, outside root,
  frozen DB opt-in, generated legacy paths.
- Plugin build/install: temp install root; manifests and skill count.
- Full run: `uv run pytest -q`.

## Evidence (2026-12-02)

- `uv run pytest -q` → **143 passed** (125 pre-existing + 18 Phase 5 tests).
- New scripts: `scripts/osp_watchdog.py`, `scripts/osp_metrics.py`,
  `scripts/osp_cleanup.py`; new skill `skills/osp-watchdog/SKILL.md`.
- Real watchdog run: `degraded; 3 ok / 4 warn / 0 fail` — gate, docs index, and
  board ok; front-matter 77 legacy docs (allowed); attention ledger used the
  project-local fallback because the sandbox denies `~/.osp`; gate-bypass
  heuristic 51 commits vs 43 archived requests; 9 tracked changes on `master`
  before the commit.
- The fallback recorded one `ledger_unwritable` failure; the gate-bypass
  heuristic is a warn only and does not count as a confirmed failure.
- Weekly review: 0 open tickets, 0/3 slots, 46 work items, 19 done in the
  window, 27 worklog entries across 12 roles, docs index 94 entries, failure
  classes `ledger_unwritable 1`.
- Cleanup: `5 deleted, 17 kept` — deleted `.osp/context/graphs`,
  `.osp/context/metrics`, `plugin`, `role-server.log`, `.screenshots`; kept
  docs, roles, worklogs, the board, the digest, and the frozen `roles.db`.
- Plugin: built `36 skills, 104 files`; installed to a temp verification root
  and then to `~/.trae-cn/plugins/local/old-school-programming/0.2.1`.
- No test wrote the real `~/.osp` ledger or the real plugin registry; every test
  used a temp ledger and the plugin tests use temp roots.

## Risks and open questions

- Gate-bypass detection is a heuristic (commits vs archived requests); it warns
  and opens a risk ticket, never auto-punishes.
- The watchdog must not turn into a dashboard; it runs on the AM cadence and
  writes one health row.
- Cleanup deletes only regenerable outputs; the frozen DB and docs are opt-in or
  protected.
- Metrics can reward busyness; the weekly review reports process counts, not
  agent scores.
- The real plugin reinstall writes to the local registry; it is the final,
  explicit step after tests.

## Write-back check

- [x] New architectural decision made? → No; TRD 06 already defines the checks
      and circuit. The heuristic/confirmed distinction is recorded here.
- [x] Conventions or architecture changed? → No; the watchdog implements TRD 06.
- [x] Project structure changed? → Yes; the digest was refreshed with
      `python scripts/osp_init.py`.
