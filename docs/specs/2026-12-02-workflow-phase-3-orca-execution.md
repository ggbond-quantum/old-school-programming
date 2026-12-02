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

K42 and K43 are **route-definition placeholders**. Their detailed lifecycles,
framing questions, TDD/evidence gates, and acceptance criteria are specified in
separate sessions. This Spec fixes only the execution substrate they run on.

| Item | Type | Scope | Evidence |
|---|---|---|---|
| K42 | Feature | a small real Feature (T-small/T-medium) | worker_done + branch + merge |
| K43 | Bug | a real defect found during the pilot | RED/GREEN + branch + merge |

The pilot uses actual Orca workers and worktrees. The Phase 3 implementation
itself is K41; K42 and K43 are separate work items.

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

- [ ] `skills/osp-dispatch/SKILL.md` and `skills/osp-merge/SKILL.md` exist with valid frontmatter and the required sections.
- [ ] `scripts/osp_brief.py` builds a self-contained brief from the role package, primary document, and last five worklog records; it refuses missing role/doc/not-doing; tests pass.
- [ ] `scripts/osp_events.py` maps `worker-start` / `worker-done` / `ask` / `escalation` / `merge` to the expected writes; an unknown event exits non-zero; tests pass.
- [ ] `roles/am/role.toml` exposes `DP` and `MG`; `osp-workflow` steps 7 and 10 reference the new skills; `docs/README.md` lists them.
- [ ] The brief is bounded: a test proves it does not copy the whole repository and refuses an oversized context.
- [ ] The merge gate covers commit gate → branch → AM first pass → human ticket → AM merge; no auto-merge; fixtures prove the refusal paths.
- [ ] AM restart rehydrates slots and `session_refs`; Orca unavailable falls back to L0 and records it.
- [ ] `uv run pytest -q` is green; CI never calls a live Orca.
- [ ] The execution substrate passes fixture and dry-run verification; K42/K43 route Specs are deferred to separate sessions, and their completion is tracked there.
- [ ] The state stays in OBSERVING; no hook or gate behavior changes.

## Test plan

- `tests/test_osp_brief.py`: brief composition, missing role/doc refusal, size bound, last-five worklog tail.
- `tests/test_osp_events.py`: each event's exact writes; unknown event refusal; idempotent re-run.
- `tests/test_osp_skill_frontmatter.py` (if not covered): the new skills have `name` + `description`.
- Merge gate fixtures: approved vs missing ticket, mismatched message, offline gate.
- Recovery fixture: restart with open slots and orphan dispatches.
- Full run: `uv run pytest -q`.
- The K42/K43 pilot is a manual follow-up after the Feature/Bug route Specs exist.

## Risks and open questions

- Orca CLI drift: pin the commands in `osp-dispatch`; validate against the installed version before the pilot.
- Local branch merge requires a clean main and conflict handling; there is no remote review.
- Worker transcript availability: the worklog stores dispatch ids, not full transcripts.
- Windows/WSL path differences: briefs use project-relative POSIX paths.
- Feature and Bug route details are intentionally deferred; K42/K43 cannot start until those sessions produce their Specs.

## Write-back check

- [ ] New architectural decision made? → ADR if the merge/event contract changes
- [ ] Conventions or architecture changed? → update TRD 04/05
- [ ] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
