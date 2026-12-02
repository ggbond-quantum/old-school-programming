---
id: trd-super-agent-workflow-07-metrics-rollout-and-out-of-scope
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 07 Metrics, Rollout, and Out of Scope

> Up: [index.md](index.md) · Previous: [06 Failure Handling and Watchdog](06-failure-handling-and-watchdog.md)

## Metrics: Measure Only What Changes Behavior

| Group | Metric | Source | Desired direction |
|---|---|---|---|
| Attention | Touch usage per item (`used / budget`) | inbox + worklog | Within budget; trending down |
| Attention | Decision latency (opened to answered) | inbox events | Down |
| Attention | Queue depth and oldest ticket age | inbox | Bounded (≤6, ≤48h) |
| Attention | Immediate interruptions per day | inbox type | Down |
| Attention | Recommendation override rate | answer vs recommendation | Observe; not a target |
| Flow | Cycle time by type | kanban + worklog | Down |
| Flow | Blocked time | `blocked` dwell | Down |
| Flow | Rework rate (rejected/reopened acceptance) | tickets + worklog | Down |
| Quality | Gate bypass count | `git log` vs commit-history | **0** |
| Quality | Acceptance rejection rate | tickets | Down |
| Quality | Document drift count | index rebuild diff | **0** |
| Quality | Repeat failure rate | watchdog + retro | Down |

**Anti-metrics** (cost observations only, never targets): lines of code, number of commits, number of dispatched tasks, agent utilization, token spend. They reward busyness, not delivery.

## Metric Cadence

- **Every work item close**: a mini-retro—did touches exceed budget, was there rework, was a decision overridden.
- **Weekly**: attention and flow summary—queue, interruptions, cycle time, failure classes.
- **Monthly**: evolution review—decide **one** process change only (template / skill / gate / role boundary).
- No daily dashboard; watching a dashboard is itself an attention cost.

## Rollout Phases

| Phase | Content | Pass condition |
|---|---|---|
| Phase 0 | Freeze this design: TRD + selection record; update docs/README and the glossary | You approve; no behavior change |
| Phase 1 | File contracts and migration: keep role definitions in `roles/` and worklogs in `.osp/roles/`, add front-matter to templates, new kanban schema, inbox/index/attention ledgers, path reference updates | Index rebuild matches; no broken links; old 36 rows marked legacy; schema tests pass |
| Phase 2 | AM and attention protocol, single-host L0 first: add `am` / `algo-designer`, retire dev/osp-architect, rewrite `osp-workflow`, add triage/attention skills | One Feature, one Bug, and one Architecture item complete; touches within budget; zero bypasses |
| Phase 3 | Orca execution L1: role blueprint export, worker dispatch, local branch merge gate, event write-back | One Feature + one Bug complete; both commit/merge gates pass; AM restart recovers |
| Phase 4 | Algorithm/Experiment and the global attention ledger | One Algorithm item with a child Experiment; 2 projects share 3 slots without overload; ledger rebuilds |
| Phase 5 | Watchdog automation, metrics, cleanup | Weekly review runs; failure classes recorded; legacy paths removed; plugin reinstalled |

Each phase runs in `OBSERVING`; `ARMED` only after the pass condition. No behavior changes before Phase 1.

## Existing-Asset Migration Order

1. **Roles**: `git mv` the root `roles/` into `roles/`, merge with legacy worklogs; add `am`, `algo-designer`; mark `dev`, `osp-architect` inactive.
2. **Documents**: add front-matter to new templates; do not rewrite legacy documents; mark them `legacy` in the index.
3. **Kanban**: mark K1–K36 `type=legacy`, `status=done`; do not backfill types/links; K37 onward uses the new schema.
4. **Skills**:
   - path/schema-only changes: `osp-board`, `osp-init`, `osp-help`, `osp-status`, `osp-sprint-planning`, `osp-correct-course`, `osp-create-epics-and-stories`;
   - rewrite: `osp-workflow` → AM playbook;
   - new: `osp-triage`, `osp-attention`, `osp-merge`, `osp-algorithm`, `osp-watchdog`;
   - other document/research/review skills stay unchanged.
5. **Plugin**: the packager ships `roles/` templates and skills; the installer only seeds missing roles, never overwriting customized ones.

## Out of Scope

- Module analysis and evaluation (TopoCodology), a separate project.
- Server, database, console, terminal CLI—removed, not reintroduced.
- Multi-user teams, RBAC, permissions; the current model is single-account.
- IM / Slack / email channels; the protocol is channel-agnostic, but integration is later.
- Cross-machine sync; the global attention ledger is a **machine-local** file.
- Agent performance scoring; measure the process, not "who worked harder".
- Domain skills (music, ML, etc.); the workflow routes and accepts, but does not own domain knowledge.

## Risks and Open Questions

1. **AM model capability**: triage and routing are judgment-heavy. Start with a mid-tier model and watch the override rate.
2. **Human discipline**: the human can bypass the AM and talk to workers. The protocol cannot enforce this; it can only make the right path easier—worker prompts say "do not talk to the human", and all decisions still go to the inbox.
3. **Orca coupling**: the CLI will change. File write-back is the insulation layer, but dispatch/merge adapters must follow Orca upgrades.
4. **Multiple machines**: the global ledger does not sync; two machines can double-book slots. Manual sync short term, redesign later.
5. **Role count**: 10 active roles is a lot. After three months, retire the rarely used ones by usage frequency.
6. **Slot count 3 may be too low**: run two weeks and adjust with touch data, not intuition.

## Success Criteria

- A fresh AM session can continue without reading any old chat history.
- One work item of each of the five types completes within its touch budget.
- Zero irreversible actions happen without a human decision.
- Zero commits/merges happen without evidence.
- Queue depth ≤ 6; oldest ticket ≤ 48 hours.
- Docs index rebuild is deterministic and reproducible.
