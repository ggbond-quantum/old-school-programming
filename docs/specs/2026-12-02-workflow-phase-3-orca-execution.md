---
id: spec-2026-12-02-workflow-phase-3-orca-execution
type: spec
work_item: K41
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Workflow Phase 3 — Orca Execution (L1)

- Date: 2026-12-02
- Status: draft
- traces_to: TRD [04 Execution Protocol](../trd/2026-12-02-super-agent-workflow/04-execution-and-orca.md), [07 Rollout](../trd/2026-12-02-super-agent-workflow/07-metrics-rollout-and-out-of-scope.md)
- Tech refs: TRD 05 file contracts

## Background

Phase 2 delivered the AM, triage, and the attention protocol in single-host L0.
Phase 3 connects the AM to Orca: role blueprints become worker briefs, work is
dispatched into isolated worktrees, the local branch merge gate is enforced, and every
Orca event is written back to files. The AM remains the scheduler; Orca is the
execution transport, not the truth source.

## Scope

**In scope**

- Role blueprint export and a self-contained worker brief builder.
- Orca dispatch: run/task creation, `worker-start`, `send`, `worker-read`,
  `worker_done`, worktree placement, and parallel limits.
- Local branch merge gate: branch commit gate, AM first pass on the branch diff, human approval, AM merge.
- Event write-back for `worker-start`, `worker-done`, `ask`, `escalation`, merge.
- L1 recovery and L0 fallback.
- Tests with Orca fixtures; no live Orca calls in CI.
- A two-item pilot: one Feature and one Bug.

**Out of scope**

- Algorithm Notes, Experiment lifecycle, and the global attention ledger (Phase 4).
- Watchdog automation, metrics, and cleanup (Phase 5).
- New OSP runtime, server, console, or terminal CLI.
- Changes to the commit or evidence gates.
- PR-hosted merge; this project uses local branches only.
- Detailed Feature and Bug route definitions; their Specs and pilots are separate sessions.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Brief builder | `scripts/osp_brief.py`: read `roles/<id>/role.toml` + `SKILL.md`, the last five `.osp/roles/<id>/worklog.jsonl` records, the primary doc, and an `.osp/context/` excerpt; emit a bounded Markdown brief |
| 2 | Dispatch skill | `skills/osp-dispatch/SKILL.md`: brief format, `worker-start`/`send`/`worker-read`, worktree placement, parallel limits, dispatch id recording |
| 3 | Merge skill | `skills/osp-merge/SKILL.md`: local branch, AM first pass, merge ticket, human approval, AM merge |
| 4 | Event mapper | `scripts/osp_events.py`: map `worker-start` / `worker-done` / `ask` / `escalation` / `merge` to the exact file writes |
| 5 | AM wiring | `roles/am/role.toml` menu entries `DP` and `MG`; `skills/osp-workflow/SKILL.md` steps 7 and 10 reference the new skills |
| 6 | Recovery | AM restart: rehydrate slots, session_refs, and open tickets; Orca unavailable → L0 with a recorded note |
| 7 | Docs | `docs/README.md` skills list and the L1/L0 distinction |
| 8 | Pilot | K42 Feature + K43 Bug through Orca; commit and merge gates; AM restart recovery |

## Contracts

### Worker brief

The brief is self-contained and bounded:

```
Target: <one sentence>
Change: <specific behavior>
Constraints: <conventions, prohibitions>
May edit: <project-relative paths>
Done evidence: <commands + expected results>
Context: <primary doc, role package, ADR/Algorithm Note, context excerpt>
Placement: <machine / worktree>
```

The builder refuses a missing role package, a missing primary document (except
T-small), or an item that is not `doing`. It never includes the whole repository.

### Event write-back

| Orca event | File write | Writer |
|---|---|---|
| `worker-start` | worklog line with `session_ref`; item `session_refs` | AM |
| `worker-done` | worklog line with summary/files/commit/evidence | AM |
| `ask` | within authority → AM answer recorded; outside → inbox ticket | AM |
| `escalation` | worklog line + item `blocked` + incident ticket | AM |
| merge | worklog line + merge commit + docs index | AM |

Non-P0 events land within one checkpoint; P0 lands immediately.

### Local branch merge gate

1. The worker passes the commit gate on its branch and leaves the branch for integration.
2. The AM does a first pass on `git diff <main>...<branch>`: scope, files, evidence, conflicts, and local checks.
3. The AM opens a mandatory `merge` ticket; silence blocks.
4. The human approves.
5. The AM merges the branch into the main branch (no-ff by default; conflicts resolved before the ticket).
6. The AM records the merge commit, worklog, docs index, and closes the task.

PR-hosted merge is out of scope for this project; a future phase may add it.

### L1 recovery

- On AM restart: read state, board, inbox, worklogs; list Orca runs/workers; adopt
  or close orphans; correct `session_refs`; re-derive slots.
- If Orca is unavailable: mark `L0`, run sequentially, record the degradation,
  and reconcile when Orca returns.

## Pilot

The two pilot items are **allocated in separate sessions** together with their
Feature and Bug route Specs; this Spec reserves no pilot ids. The `K42` and `K43`
rows on the board belong to the Feature route work, not to this pilot. This Spec
fixes only the execution substrate the pilots will run on: brief, dispatch
events, local branch merge gate, and recovery.

The pilot will use actual Orca workers and worktrees once those route Specs
exist. The Phase 3 implementation itself is K41.

## Route handoff

The following decisions belong in separate sessions:

**Feature route**

- framing questions and the one-pause requirement confirmation;
- Spec shape, size tier, and acceptance criteria;
- RED/GREEN evidence and write-back;
- merge/accept checkpoints and attention budget.

**Bug route**

- reproduction (RED) and the regression test (GREEN);
- root-cause record and "no unrelated changes" scope;
- T-small batching and regression retention;
- merge/accept checkpoints and attention budget.

Both routes consume `roles/r-analyst` for framing, `roles/engineer` for TDD,
`roles/reviewer` for evidence, and the AM/attention protocol from Phase 2.

## Acceptance criteria

- [x] `skills/osp-dispatch/SKILL.md` and `skills/osp-merge/SKILL.md` exist with valid frontmatter and the required sections.
- [x] `scripts/osp_brief.py` builds a self-contained brief from the role package, primary document, and last five worklog records; it refuses missing role/doc/not-doing; tests pass.
- [x] `scripts/osp_events.py` maps `worker-start` / `worker-done` / `ask` / `escalation` / `merge` to the expected writes; an unknown event exits non-zero; tests pass.
- [x] `roles/am/role.toml` exposes `DP` and `MG`; `osp-workflow` steps 7 and 10 reference the new skills; `docs/README.md` lists them.
- [x] The brief is bounded: a test proves it does not copy the whole repository and refuses an oversized context.
- [x] The merge gate covers commit gate → branch → AM first pass → human ticket → AM merge; no auto-merge; fixtures prove the refusal paths.
- [x] AM restart rehydrates slots and `session_refs`; Orca unavailable falls back to L0 and records it.
- [x] `uv run pytest -q` is green; CI never calls a live Orca.
- [x] The execution substrate passes fixture and dry-run verification; the Feature/Bug route Specs and their pilot items are deferred to separate sessions.
- [x] The state stays in OBSERVING; no hook or gate behavior changes.

## Test plan

- `tests/test_osp_brief.py`: brief composition, missing role/doc refusal, size bound, last-five worklog tail.
- `tests/test_osp_events.py`: each event's exact writes; unknown event refusal; idempotent re-run.
- `tests/test_osp_skill_frontmatter.py` (if not covered): the new skills have `name` + `description`.
- Merge gate fixtures: approved vs missing ticket, mismatched message, offline gate.
- Recovery fixture: restart with open slots and orphan dispatches.
- Full run: `uv run pytest -q`.
- The K42/K43 pilot is a manual follow-up after the Feature/Bug route Specs exist.

## Evidence (2026-12-02)

- `uv run pytest -q` → **109 passed** (80 pre-existing + 26 Phase 3 tests +
  3 board tests from the in-flight Feature route work).
- New scripts: `scripts/osp_brief.py`, `scripts/osp_events.py`,
  `scripts/osp_merge_gate.py`; new tests: `tests/test_osp_brief.py` (8),
  `tests/test_osp_events.py` (9), `tests/test_osp_merge_gate.py` (8).
- Orca surface verified against the installed CLI: `orca --version` = 1.4.286;
  `run-create`, `task-create`, `worker-start`, `worker-show`, `worker-read`,
  `send`, and `task-update` help captured in `/osp-dispatch`.
- No test calls a live Orca: merge-gate and event fixtures use temporary Git
  repositories and local JSON files only.
- Merge gate refusal paths proven: missing ticket, mismatched message/mismatch
  approval, offline hooks, out-of-scope files, merge conflicts, and a merge
  attempt without approval leaving the integration branch unchanged.
- The integration branch resolves as `main`, else `master`, else the current
  branch; this repository uses `master`, and a fixture covers that fallback.
- Recovery fixture: `osp_events.py recover` rehydrates `session_refs`, open
  tickets, and orphans; `--orca-unavailable` records an AM `L0` worklog line.
- The Feature and Bug route Specs, and their pilot items, remain separate
  sessions; K42/K43 on the board are Feature route work.

## Risks and open questions

- Orca CLI drift: pin the commands in `osp-dispatch`; validate against the installed version before the pilot.
- Local branch merge requires a clean main and conflict handling; there is no remote review.
- Worker transcript availability: the worklog stores dispatch ids, not full transcripts.
- Windows/WSL path differences: briefs use project-relative POSIX paths.
- Feature and Bug route details are intentionally deferred; K42/K43 cannot start until those sessions produce their Specs.

## Write-back check

- [x] New architectural decision made? → No; TRD 04/05 already define the
      merge/event contract.
- [x] Conventions or architecture changed? → No; this Spec implements the
      existing contract.
- [x] Project structure changed? → Yes; the digest was refreshed with
      `python scripts/osp_init.py`.
