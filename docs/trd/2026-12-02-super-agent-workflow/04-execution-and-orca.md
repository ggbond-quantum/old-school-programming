---
id: trd-super-agent-workflow-04-execution-and-orca
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 04 Execution Protocol and Orca Mapping

> Up: [index.md](index.md) · Previous: [03 Attention Protocol](03-attention-protocol.md) · Next: [05 State Layout and File Contracts](05-state-layout-and-file-contracts.md)

## Three Layers to Orca

| OSP concept | Orca primitive | Note |
|---|---|---|
| AM | Resident bot chat + `orca orchestration` | No code; schedules and records only |
| Specialist role | Resident bot chat, summonable | The human may talk directly |
| Execution role | worker (`worker-start`) | No human contact |
| Work item | One or more Runs | A Run is an execution episode, not the truth |
| Task | Orca Task + dispatch | `task-create` + `worker-start` |
| Decision gate | `ask` / `reply` (immediate only) + inbox | Tickets are the truth |
| Merge gate | Local branch + AM first pass + human approval + AM merge | The second gate, independent of the commit gate |

Roles are decoupled from agents: `roles/<id>/` defines persona and responsibility; the Orca agent id is only an execution engine. A role can switch agents while its work log stays attributed to the same `role_id`.

## The Three Layers

| Layer | Role | Human-visible | Responsibility |
|---|---|---|---|
| Manager | `am` Account Manager | Yes (home) | Entry, triage, state, scheduling, attention queue, P0 watch, branch first pass, merge execution |
| Counsel | `pm` Product Manager | Yes | Product scope, priorities, PRD |
| Counsel | `r-analyst` Requirement Analyst | Yes | Per-item requirement grilling, acceptance criteria, Spec |
| Counsel | `architect` Architect | Yes | Architecture decisions, invariants, ADR/TRD |
| Counsel | `algo-designer` Algorithm Designer | Yes | Problem formalization, metrics, baselines, experiment protocol, Algorithm Note |
| Counsel | `ux-designer` UX Designer | On demand | Flows, states, interaction contracts |
| Counsel | `b-analyst` Business Analyst | On demand | Early exploration, research, feasibility |
| Counsel | `builder` Agent Builder | On demand | Design and evolve role packages |
| Execution | `engineer` Engineer | No | Implementation, TDD, small steps |
| Execution | `reviewer` Reviewer | No | Independent review, evidence, write-back |

Retired: `dev` (merged into `engineer`) and `osp-architect` (split into `architect` and `reviewer`). Retirement = keep the directory, mark `status = "inactive"` in `role.toml`, keep the worklog.

## Role Packages and Task Briefs

Before dispatch, the AM reads files and assembles three things:

1. **Role package**: `roles/<id>/role.toml` + `SKILL.md` + the last five worklog entries;
2. **Work item context**: primary document path, related ADR/Algorithm Note, `.osp/context/` digest;
3. **Task brief**: target, change, constraints, editable scope, done evidence, context references, execution machine.

The brief must be self-contained: the worker does not need to read the whole repository and does not need to ask the human. If information is missing, it may only `ask` the AM; it must not guess.

## Dispatch Sequence

```
Human → AM          propose a requirement / question
AM                  intake triage → work item K<n>
AM → Specialist     framing conversation (human participates)
Specialist → AM     framing conclusion + primary document
AM → Orca           run-create → task-create → worker-start
worker              RED → GREEN → commit gate → branch
worker → AM         worker_done + evidence
AM → reviewer       independent review
reviewer → AM       verdict + evidence
AM                  branch first pass → human (merge ticket)
Human → AM          approval
AM                  merge + worklog + docs index + close task
```

## Parallelism Rules

- Across work items: limited by attention slots, not by agent count.
- Within a work item: independent tasks may run in parallel, about 4 workers at a time; start the rest as others return.
- Write conflicts: one writer per worktree; two tasks touching the same file must serialize or split into different worktrees.
- The document line and the coding line may run in parallel; within the coding line, the same module still has a single writer.

## Event-to-File Protocol

This is the core discipline of Option C: **Orca events are triggers; files are the truth**.

| Orca event | Write-back location | Writer |
|---|---|---|
| `worker-start` | Work item `session_refs` + worklog | AM |
| `worker_done` | worklog (summary/files/commit/evidence) + Spec checkboxes | AM |
| `ask` | Within authority → AM answers and records; otherwise → inbox ticket | AM |
| `escalation` | Work item `blocked` + incident ticket | AM |
| merge | worklog + merge record | AM |
| Document change | `.osp/docs/index.jsonl` event | AM |

Non-P0 events are written within one checkpoint; P0 immediately. If the AM crashes, the next AM rebuilds state from files; Orca history is reference only.

## Escalation and Anomalies

- Worker `ask` → the AM first checks its authority boundary; if outside, route to the relevant specialist or open a ticket; **never answer on the specialist's behalf**.
- Worker stops without `worker_done` → use `worker-show` to distinguish `lost` from `exited`; silence and time are not proof of exit, and must not trigger automatic retries of irreversible operations.
- Two workers conflict → the AM serializes them or splits worktrees; no two writers on the same file.
- Gate offline → treat as P0; no merges until restored.
- AM session dies → the new AM recovers from inbox + state + kanban; no state loss.

## Merge Gate

1. The worker passes the commit gate on its branch and leaves the branch for integration.
2. The AM does a first pass on `git diff <main>...<branch>`: scope, files, evidence, conflicts, and local checks. The first pass only decides "is this ready for the human"; it is not a deep code review.
3. The AM opens a merge ticket and hands the first-pass opinion to the human.
4. After human approval, the AM merges the branch into the main branch (no-ff by default; conflicts resolved before the ticket).
5. The AM records the merge commit, worklog, docs index, and closes the task.

The merge ticket is mandatory; silence blocks; never auto-merge. PR-hosted merge is out of scope for this project.

## Single-Host Degradation Without Orca

| Capability | Orca mode | Single-host mode |
|---|---|---|
| Execution | worker + worktree | Sequential sub-agents or the same agent |
| Parallelism | Multiple worktrees | Serial or limited parallelism |
| Merge gate | Local branch + AM first pass + human approval | Local branch + AM first pass + human approval (sequential) |
| Counsel channel | Separate bot chat | Role hat / skill |
| Attention protocol | inbox | **Exactly the same** |
| Truth source | Files | **Files** |

Degradation changes only the execution transport, not the protocol. This is where the "zero-dependency, works out of the box" constraint lands.

## Prohibitions

- **AM**: no source edits; no answering product/architecture/algorithm questions for specialists; no approving one-way doors, acceptance, or scope; no bypassing commit/merge gates; no treating Orca state as truth.
- **worker**: no direct contact with the human; no `--no-verify`; no files outside the brief; no self-acceptance; no merging.
- **reviewer**: no merging; no editing the code under review; no self-review using the author's context.
- **Specialist**: no dispatching, no merging; only documents within their responsibility.
