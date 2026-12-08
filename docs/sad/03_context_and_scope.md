---
type: sad
version: 0.3.5
applies_to: 0.3.5
---

# 03 Context and Scope

> Up: [index.md](index.md) · Previous: [02 Architecture constraints](02_architecture_constraints.md) · Next: [04 Solution strategy](04_solution_strategy.md)

## Business context

OSP sits between a single human and an optional multi-agent execution platform.
It decides **what deserves human attention**, **which document is the truth for
each work item**, and **which gate must pass before work moves forward**.

```mermaid
flowchart LR
    Human[Human client / account owner] -->|decisions, acceptance| AM[Account Manager]
    AM -->|framing, decisions| Specialists[Specialists: pm, r-analyst, architect, algo-designer, ux, ui, b-analyst, builder]
    Specialists -->|durable documents| Docs[(docs/)]
    AM -->|briefs, dispatch| Orca[Orca L1]
    Orca -->|runs, tasks, events| Workers[Engineer / Reviewer]
    Workers -->|commits, evidence| Git[(Git)]
    Git -->|branch, merge| Docs
    AM -->|state, tickets, board| State[(.osp/)]
    Docs -->|front-matter| Index[(docs index)]
    State -->|derived| Index
    Home[(~/.osp/attention.jsonl)] -.->|global slots| AM
    TopoCodology[TopoCodology] -.->|module analysis| Architect
```

### People and roles

| Party | Relationship to OSP | Expectation |
|---|---|---|
| Human client | The only human account | Low-attention decisions; no irreversible action without consent. |
| Account Manager | Manager layer, the home channel | Complete state, bounded queue, correct routing. |
| Specialists | Counsel layer, direct channels | Precise documents and decisions in their domain. |
| Workers | Execution layer, no human contact | Self-contained briefs and a clear done condition. |
| Maintainer | Future reader of this SAD | One current architecture entry and no link rot. |

A role's `[[menu]]` is a responsibility extension, not a tool whitelist; any
role may use any capability recorded in `.osp/capabilities.md`.

### Systems

| System | Relationship | Boundary |
|---|---|---|
| Git | Stores code and durable docs; enforces commit and merge gates. | OSP never rewrites history unilaterally. |
| Orca | Optional execution platform: runs, tasks, workers, worktrees. | Orca events are triggers; files are truth. |
| Plugin host (Trae / Claude) | Loads roles, skills, hooks, and the plugin UI. | The host is replaceable; OSP contracts stay. |
| TopoCodology | External module-analysis project (`topo graph`, `topo eval`). | OSP consumes CLI/JSON only; no in-process dependency. |
| Installed external capability (MCP / plugin / skill) | Supplies a capability OSP does not implement; selected by the mandatory capability check. | OSP owns the process and evidence; the external tool executes the capability. Overlapping method specs are not dependencies. |
| Operating system | Filesystem, home directory, Git hooks, Python runtime. | Single machine; no cross-machine sync. |

## Technical context

```mermaid
flowchart TB
    subgraph Host[Developer machine]
        Project[Project repository<br/>docs/, roles/, skills/, scripts/, .osp/]
        Home[Home directory<br/>~/.osp/attention.jsonl]
        Hooks[Git hooks<br/>pre-commit / commit-msg / post-commit]
    end
    Project -->|commit requests| Hooks
    Hooks -->|archive evidence| Project
    Project -->|slots| Home
    Project -->|optional dispatch| OrcaCLI[Orca CLI]
    OrcaCLI -->|runs and tasks| Workers[Worker worktrees]
    Workers -->|branches| Project
```

### External interfaces

| Interface | Direction | Data | Contract |
|---|---|---|---|
| Plugin host | in/out | Skills, role packages, hook events | `plugin/` package manifests and `.trae/hooks.json` |
| Git | in/out | Commits, branches, merges, diffs | Hooks and local branch merge gate |
| Orca CLI | out/in | Runs, tasks, worker events | `scripts/osp_events.py`, `scripts/osp_brief.py` |
| Home filesystem | out/in | Attention slot events | `~/.osp/attention.jsonl` + lock |
| TopoCodology | out | Repository path; graph/eval JSON | CLI only, no import |
| Operating system | in | Paths, process, locks, timestamps | Python `pathlib`, standard library |

## Scope

**Inside:** the seven work types and their lifecycles; the attention protocol;
the execution protocol and Orca mapping; file contracts and state layout;
failure handling and the watchdog; document types and the SAD; metrics and
rollout; capability routing; installation, packaging, and versioning.

**Outside:** TopoCodology internals; any server, database, console, or terminal
CLI; multi-user teams, RBAC, and permissions; IM/Slack/email integration;
cross-machine sync; agent performance scoring; domain knowledge for specific
fields.

## Context-level invariants

1. A human decision is never inferred from silence on an irreversible item.
2. A commit or merge never bypasses the gate, even when the evidence looks
   obviously correct.
3. The SAD never becomes a `primary_doc`; work-item continuity stays on the
   Spec, ADR, or Algorithm Note.
4. Losing Orca loses execution history, not truth; losing the inbox loses open
   tickets, not decisions already recorded in documents.
