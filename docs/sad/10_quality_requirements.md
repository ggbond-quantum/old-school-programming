---
type: sad
version: 0.6.1
applies_to: 0.6.1
---

# 10 Quality Requirements

> Up: [index.md](index.md) · Previous: [09 Architecture decisions](09_architecture_decisions.md) · Next: [11 Risks and technical debt](11_risks_and_technical_debt.md)

## Quality goals

```mermaid
flowchart TB
    Q[OSP quality] --> Q1[Truth recoverability]
    Q[OSP quality] --> Q2[Attention economy]
    Q[OSP quality] --> Q3[Gate integrity]
    Q[OSP quality] --> Q4[Execution portability]
    Q[OSP quality] --> Q5[Document navigability]
    Q[OSP quality] --> Q6[Deterministic tooling]
```

## Quality scenarios

| ID | Stimulus | Expected response | Measure |
|---|---|---|---|
| QS1 | A new route-lead session starts with no chat history. | Rebuild state from `state.md`, `kanban.md`, inbox, worklogs, and the global ledger; present a resumed digest. | The session can name in-flight, blocked, and human-action items without reading old chat. |
| QS2 | The acceptance queue reaches 6. | Stop dispatching; clear the queue; park or defer new work. | Queue depth ≤ 6; oldest ticket ≤ 48h. |
| QS3 | A one-way-door decision is about to be executed and the human is silent. | Block; never auto-execute. | Zero irreversible actions without a human decision. |
| QS4 | A commit is attempted without a request or evidence. | The commit gate refuses; the branch cannot merge. | Zero commits/merges without evidence; gate-bypass count 0. |
| QS5 | Orca becomes unavailable mid-flight. | Report the blocker to the user, stop new dispatches, mark affected items blocked; reconcile on return. | No truth loss; no silent degraded mode. |
| QS6 | The docs index disagrees with a document. | The document wins; rebuild the index; record the repair. | Index drift count 0 after rebuild. |
| QS7 | A new maintainer opens the SAD. | The index reading paths answer what the system is made of, how a change flows, and where the gates are. | All three questions answerable from `docs/sad/index.md` and two linked views. |
| QS8 | A release is prepared. | `scripts/version.py`, `pyproject.toml`, `uv.lock`, and every SAD file carry the same version; the SAD check passes. | 0 version mismatches. |
| QS9 | A feature changes a module boundary. | An ADR records the decision; the affected SAD views are updated at write-back; downstream Specs are updated or marked unaffected. | SAD and decision log agree; no orphan links. |
| QS10 | A legacy document lacks front-matter. | The docs index marks it `legacy`; the watchdog warns but does not fail the build. | Legacy documents are visible and not silently rewritten. |

## Metrics

Measure only what changes behaviour.

| Group | Metric | Source | Desired direction |
|---|---|---|---|
| Attention | Touch usage per item (`used / budget`) | Inbox + worklog | Within budget; trending down |
| Attention | Decision latency (opened to answered) | Inbox events | Down |
| Attention | Queue depth and oldest ticket age | Inbox | Bounded (≤6, ≤48h) |
| Attention | Immediate interruptions per day | Inbox type | Down |
| Attention | Recommendation override rate | Answer vs recommendation | Observe; not a target |
| Flow | Cycle time by type | Kanban + worklog | Down |
| Flow | Blocked time | `blocked` dwell | Down |
| Flow | Rework rate (rejected/reopened acceptance) | Tickets + worklog | Down |
| Quality | Gate bypass count | `git log` vs commit history | **0** |
| Quality | Acceptance rejection rate | Tickets | Down |
| Quality | Document drift count | Index rebuild diff | **0** |
| Quality | Repeat failure rate | Watchdog + retrospective | Down |
| Quality | SAD version mismatch | `osp_sad_check.py` | **0** |

**Anti-metrics** (cost observations only, never targets): lines of code, number of
commits, number of dispatched tasks, agent utilization, token spend. They reward
busyness, not delivery.

## Metric cadence

- **Every work-item close:** a mini-retro — did touches exceed budget, was there
  rework, was a decision overridden.
- **Weekly:** attention and flow summary — queue, interruptions, cycle time,
  failure classes.
- **Monthly:** evolution review — decide **one** process change only (template /
  skill / gate / role boundary).
- No daily dashboard; watching a dashboard is itself an attention cost.

## Release evidence

A release is credible when all of the following are true:

- `scripts/version.py`, `pyproject.toml`, and `uv.lock` agree.
- Every `docs/sad/**` file has `type: sad`, the same `version`/`applies_to`, and
  the pair matches the software version (`python scripts/osp_sad_check.py`).
- The full test suite is green.
- `python scripts/osp_docs_index.py check` reports `index: OK`.
- `python scripts/osp_watchdog.py check --strict` reports no failed checks.
- The reference scan finds no broken links to the archived project-level TRD.
- The plugin package builds and installs at the new version.

## Rollout phases (historical)

| Phase | Content | Pass condition | Current status |
|---|---|---|---|
| Phase 0 | Freeze the workflow design; update docs/README and the glossary. | Approved; no behaviour change. | Complete |
| Phase 1 | File contracts and migration: roles/worklogs, front-matter, board schema, inbox/index/attention ledgers, path updates. | Index rebuild matches; no broken links; legacy rows marked. | Complete |
| Phase 2 | AM and attention protocol, single-host L0 first. | One Feature, one Bug, one Architecture item complete; touches within budget; zero bypasses. | Complete |
| Phase 3 | Orca execution L1, role blueprint, worker dispatch, local branch merge gate, event write-back. | One Feature + one Bug complete; gates pass; AM restart recovers. | Complete |
| Phase 4 | Algorithm/Experiment and the global attention ledger. | One Algorithm item with a child Experiment; two projects share three slots; ledger rebuilds. | Complete |
| Phase 5 | Watchdog automation, metrics, cleanup. | Weekly review runs; failure classes recorded; legacy paths removed; plugin reinstalled. | Complete |
| Phase 6 | Living SAD and change-level TRDs. | SAD version check passes; old TRD archived; docs index and watchdog are SAD-aware. | In progress (0.3.1) |

Each phase runs in `OBSERVING`; `ARMED` only after the pass condition.

## Quality requirements for this document

- One SAD per software version; no per-release snapshots.
- Every section carries the same `type: sad`, `version`, and `applies_to`.
- The reading paths in `index.md` answer the three onboarding questions.
- The decision log links every current decision to an ADR.
- A SAD text edit alone is not a decision; the ADR comes first.
- The SAD check is part of the release checklist, not the per-commit gate.
