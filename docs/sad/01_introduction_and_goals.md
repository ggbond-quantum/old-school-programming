---
type: sad
version: 0.4.2
applies_to: 0.4.2
---

# 01 Introduction and Goals

> Up: [index.md](index.md) · Next: [02 Architecture constraints](02_architecture_constraints.md)

## Requirements overview

OSP turns a human–agent workflow into files plus gates. The human owns product,
architecture, and algorithm decisions and final acceptance. A **router**
(Account Manager) owns delivery intake, the work item, the one branch/worktree,
the PM handoff, and the merge; a **worker lead** (Product Manager) owns each
delivery item's requirement, specialist chain, review loop, and commit batch; a
**decision lead** (architect or algorithm designer) owns a user-initiated
architecture/algorithm route. Specialists produce durable documents; execution
roles work in small, evidence-bearing steps. The workflow must continue across
sessions without relying on old chat history.

The system supports seven work types in two families:

| Family | Type | Primary document | Human role |
|---|---|---|---|
| Decision | Architecture | ADR (+ SAD views) | owner + acceptor |
| Decision | Algorithm | Algorithm Note | owner + acceptor |
| Delivery / evidence | Feature | Spec | requirement owner + acceptor |
| Delivery / evidence | Bug | Bug Spec (or `.osp/plan.md` for T-small) | problem reporter + acceptor |
| Delivery / evidence | Refactor | Refactor Spec | goal owner + acceptor |
| Delivery / evidence | Experiment | Spec with pre-registration | metric definer + verdict acceptor |
| Delivery / evidence | MVP | Parent Spec (+ PRD / SAD / TRD / ADR) | product owner + acceptor |

Seven user-facing workflows route these types: `osp-feature`, `osp-bug`,
`osp-refactor`, `osp-experiment`, `osp-architecture`, `osp-algorithm`, and
`osp-mvp`; the shared contracts live in `skills/osp-workflow/protocol.md`
(a document directory, not a skill).

## Quality goals

| # | Quality goal | What it means in practice |
|---|---|---|
| Q1 | **Truth recoverability** | A fresh route-lead session can rebuild the active state from `docs/**`, worklogs, the board, and the inbox. Orca history is reference only. |
| Q2 | **Attention economy** | Human attention is the scarce resource. Tickets, three global slots, checkpoints, and touch budgets bound its use. |
| Q3 | **Gate integrity** | No commit, merge, or done move without evidence. No irreversible action without a human decision. |
| Q4 | **Execution portability** | The same protocol runs with Orca workers (L1) or sequentially on one host (L0). Degradation changes transport, not truth. |
| Q5 | **Document navigability** | A maintainer can answer "what is the system made of", "how does a change flow", and "where are the gates" from this SAD and its reading paths. |
| Q6 | **Deterministic tooling** | Index rebuilds, gate checks, and the SAD version check are reproducible and testable. |

## Stakeholders

| Role / name | Contact | Expectations |
|---|---|---|
| Human client / account owner | The single human account | Decisions, acceptance, and a low-attention workflow; no gate surprises. |
| Account Manager (`am`) | Resident bot chat + `.osp/` state | A complete, current state; a bounded queue; no unanswered irreversible work. |
| Product Manager (`pm`) | Direct channel | Product scope and priorities reflected in the PRD; precise acceptance criteria and a durable Spec. |
| Architect (`architect`) | Direct channel | Current SAD, accepted ADRs, falsifiable invariants. |
| Algorithm Designer (`algo-designer`) | Direct channel | Formal problem, metric, protocol, and verdict. |
| UX Designer / Business Analyst / Builder | Direct channel, on demand | Flows, feasibility, and role packages that match the workflow. |
| Engineer (`engineer`) | Worker channel, no human contact | A self-contained brief, a clear editable scope, and a working test loop. |
| Reviewer (`reviewer`) | Worker channel, no human contact | Independence, evidence, and a clean write-back. |
| Maintainer | Repository | One current architecture entry; stable contracts; no link rot. |
| Orca | External execution platform (optional) | Runs and tasks triggered by the route lead; never the source of truth. |
| Git | Version control | Commits, branches, and merges gated by hooks. |

## Success criteria

- A fresh route-lead session can continue without reading old chat history.
- One work item of each of the seven types completes within its touch budget.
- Zero irreversible actions happen without a human decision.
- Zero commits or merges happen without evidence.
- Queue depth is at most 6; the oldest ticket is at most 48 hours old.
- The docs index rebuild is deterministic and reproducible.
- The SAD version pair matches the shipped software version at every release.

## Scope

**Covered:** role layers, work item model, seven lifecycles, attention protocol,
execution protocol and Orca mapping, file contracts, failure handling and
watchdog, metrics, rollout, and the architecture document set.

**Not covered:** TopoCodology module analysis (a separate project), server /
database / console / terminal CLI (removed and not reintroduced), multi-user
teams and RBAC, IM/Slack/email integrations, cross-machine sync, agent
performance scoring, and domain knowledge for fields such as music or ML.

## What "done" means

A work item is done only when the **reviewer evidence gate** and the **human
acceptance gate** both pass. The route lead may sign neither. Feature-route
exception: when review is skipped for a reversible change, the route lead signs
the evidence gate;
one-way doors and T-large work never skip review. The full acceptance matrix is
in [06 Runtime view](06_runtime_view.md).
