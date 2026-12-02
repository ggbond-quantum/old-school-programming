---
id: adr-2026-12-02-am-account-manager
type: adr
work_item: K39
status: accepted
supersedes: null
owner: architect
created: 2026-12-02
---

# ADR: The Account Manager and the attention protocol

- Date: 2026-12-02
- Status: accepted

## Context

The workflow now targets multi-agent platforms (Orca), and the scarce resource
is the client's attention, not agent time. The top-level design established five
work types, files as truth, and a three-layer model. What remained was a single
human entry and a protocol for what may consume attention.

## Decision

1. The **Account Manager** (AM, role id `am`) is the client's only account entry
   and the Router: triage, scheduling, state, attention queue, branch first pass,
   and merge execution.
2. The **counsel layer** (`pm`, `r-analyst`, `architect`, `algo-designer`,
   `ux-designer`, `b-analyst`, `builder`) talks to the client directly in its own
   channel; the **execution layer** (`engineer`, `reviewer`) never does.
3. Every request enters through the AM and is triaged into Feature / Bug /
   Experiment / Architecture / Algorithm with a family, size, decision class,
   attention budget, and explicit links.
4. Attention is managed by tickets in `.osp/inbox.jsonl`, a three-slot cap
   shared across projects, checkpoints, and silence defaults: reversible work
   proceeds, irreversible work blocks.
5. The AM does not write code, answer product/architecture/algorithm questions,
   approve one-way doors, accept work, or create scope.

## Alternatives considered

- **A hub-only AM that relays every specialist message** — rejected: it becomes
  a context bottleneck and loses information in transit.
- **An event-bus-only design** — rejected for Phase 2: it hides the work item and
  weakens the file truth source.
- **Several human-facing product roles without an account owner** — rejected:
  the client's attention fragments.

## Consequences

- Positive: one account, one queue, direct specialist channels; the client spends
  attention only on product, architecture, algorithm, merge, and acceptance.
- Negative / costs: the AM must be disciplined about triage and state; a weak AM
  model misroutes work.
- Follow-ups: Phase 3 adds Orca dispatch and the local branch merge gate; Phase 4 adds
  Algorithm Notes and the Experiment lifecycle; the pilot measures touches per
  work item.
