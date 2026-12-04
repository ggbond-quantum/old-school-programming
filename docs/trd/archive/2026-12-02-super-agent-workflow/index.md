---
id: trd-super-agent-workflow-index
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# TRD: Super-Agent Workflow (Top-Level Design)

- Date: 2026-12-02
- Status: draft for review
- Scope: Workflow framework on top of a multi-agent platform (Orca)
- Related ADRs:
  - [2026-12-01 OSP scope after Orca](../../../adr/2026-12-01-osp-scope-after-orca.md)
  - [2026-12-01 remove runtime CLI](../../../adr/2026-12-01-remove-runtime-cli.md)
  - [2026-12-01 module analysis split](../../../adr/2026-12-01-module-analysis-split.md)

## In One Sentence

This workflow is an **attention scheduler**: human attention is routed only to product, architecture, and algorithm decisions plus final acceptance; everything else is compiled into work items that can be executed independently, verified by evidence, and written back, then dispatched to Orca for parallel execution.

## Chapters

| Chapter | Content |
|---|---|
| [01 Object Model](01-object-model.md) | Work items, tickets, tasks, artifacts, evidence, gates |
| [02 Lifecycle and Stage Gates](02-lifecycle-and-gates.md) | Five lifecycles, TDD, three gate groups, touch budget |
| [03 Attention Protocol](03-attention-protocol.md) | Tickets, interruption rights, slots, checkpoints, silence |
| [04 Execution Protocol and Orca Mapping](04-execution-and-orca.md) | Three layers to Orca, briefs, dispatch, write-back, degradation |
| [05 State Layout and File Contracts](05-state-layout-and-file-contracts.md) | `.osp/` layout, truth hierarchy, fields, rebuild, migration |
| [06 Failure Handling and Watchdog](06-failure-handling-and-watchdog.md) | Failure classes, watchdog, circuit breakers, retrospectives |
| [07 Metrics, Rollout, and Out of Scope](07-metrics-rollout-and-out-of-scope.md) | Metrics, phases, migration order, risks |

## Decision Summary

| # | Decision |
|---|---|
| 1 | One human account: the AM (Account Manager); the work item is the unit of continuity |
| 2 | Documents + work logs are the truth; logs can locate sessions |
| 3 | Product/architecture/algorithm are human-exclusive; everything else follows reversibility; reversible silence proceeds, irreversible silence blocks |
| 4 | Three attention slots, global across projects; T-small items share a slot |
| 5 | Five work types: Feature / Bug / Experiment / Architecture / Algorithm; two families |
| 6 | Three layers: manager / counsel / execution; specialists interrupt directly by domain |
| 7 | Every work item requires a recorded framing conversation |
| 8 | Decision types produce ADR/TRD/Algorithm Note; delivery/evidence types produce a Spec |
| 9 | Two-gate model: reviewer evidence gate + human acceptance gate |
| 10 | Option C: work-item-centric; files are state, Orca is the trigger |
| 11 | Commit gate on the branch, merge gate on the local branch; human approves, AM merges |
| 12 | Agents may open backlog proposals; P0 may open doing; no self-awarded done |

## Glossary

- **AM (Account Manager)**: the single account entry, scheduler, and state holder.
- **Work Item (`K<n>`)**: the unit of continuity and scheduling.
- **Decision Ticket (`D<n>`)**: the only thing allowed to consume human attention.
- **Slot**: an attention seat held by a work item in a human-facing stage.
- **Checkpoint**: the moment the AM presents tickets in a batch.
- **Framing**: the mandatory human-agent conversation before a work item enters execution.
- **Two-gate model**: reviewer evidence gate + human acceptance gate.

## Scope

Covered: role layers, work item model, lifecycle, attention protocol, execution protocol, file contracts, failure handling, metrics, and rollout.

Not covered: TopoCodology module analysis; server/console/CLI; multi-user teams; IM/Slack integrations; cross-machine sync.

## Success Criteria

- A fresh AM session can continue without reading old chat history.
- One work item of each of the five types completes within its touch budget.
- Zero irreversible actions happen without a human decision.
- Zero commits/merges happen without evidence.
- Queue depth ≤ 6; oldest ticket ≤ 48 hours.
