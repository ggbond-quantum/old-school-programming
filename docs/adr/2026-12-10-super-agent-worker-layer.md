---
id: adr-2026-12-10-super-agent-worker-layer
type: adr
work_item: K95
status: accepted
supersedes: null
owner: pm
created: 2026-12-10
---

# ADR: Super-Agent Worker Layer

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

## Context

OSP gives the Router role to the AM, but the AM accumulated duties far beyond
routing: it dispatches every specialist, schedules every stage, and relays the
work item end to end. In an Orca multi-bot session this produced excessive
AM-to-bot handoffs, which cost time and tokens, and every bot session opened its
own child branch (K90/K94), multiplying branch and merge overhead. The client's
intent note (`docs/intent/new_structure.md`) proposes the dsh Super-Agent shape:
`User -> Router(AM) -> Worker`.

The client confirmed four framing decisions: one Feature item with an ADR; in
`direct` delivery the PM is the single user interface (architecture/algorithm
routes stay user-initiated to the architect/algo-designer); one work item uses
one branch and one worktree; the PM owns all commits and commits after review.

## Decision

1. **Three lead roles.** The **router** (AM) owns intake/triage, the work item,
   the branch/worktree, dispatch to the worker lead, the merge queue, and close;
   it routes no specialists and decides no product, architecture, or algorithm
   question. The **worker lead** (PM) owns every delivery item (feature, bug,
   refactor, experiment, mvp) in both modes: framing, requirement documents,
   specialist dispatch, the review loop, commit control, and the done signal.
   In `relay` the PM also carries the router duties. The **decision lead**
   (architect or algo-designer) owns an architecture/algorithm item from
   user-initiated intake to close and presents its own decisions; no router or
   worker layer sits above it.
2. **One work item, one branch, one worktree.** Delivery roles work
   sequentially in the item worktree; per-role child branches are retired for
   delivery work. Placement still follows the `orca worktree create` receipt,
   and every receiving role keeps the placement self-check.
3. **Handoffs follow the layers.** In `direct`, the AM hands off only to the
   PM bot; the PM hands off to specialist bots. In `relay`, the PM calls
   sub-agents with an L0 brief. A failed handoff blocks the item; there is no
   worker, L0, or self-execution fallback.
4. **Requirement first, then a post-review commit batch.** The PM commits the
   requirement artifact (PRD, or Plan + Spec) before design starts. After the
   independent reviewer passes the worktree, the PM commits in order:
   architecture documents, implementation documents, code, then `.osp/`
   worklogs and board. Each commit carries a commit request that names the
   producing role; the PM approves and executes. The reviewer stays
   independent; the client gates and script gates are unchanged.
5. **Client surface follows the route.** Delivery items speak to the client
   through the PM; decision items through the decision lead; router-level
   merge/blocked decisions through the AM (PM in relay). Every role appends its
   worklog after its task; the PM commits the batch.

## Plain-language summary (mandatory, ≤ 150 words)

The AM was doing everyone's job: receiving the request, choosing the
specialist, scheduling each step, and merging. That is why the bots talked to
each other so much. This decision turns the AM into a pure router: it opens the
work item, creates one branch and worktree, hands the whole item to the product
manager, and later merges. The product manager becomes the item's single lead,
the only delivery-route voice to the user, and the only committer; the
architect, engineer, and reviewer stay workers inside that item. Architecture
and algorithm requests skip this chain: the user starts them directly with the
architect or algorithm designer. The cost: the PM is a per-item bottleneck, and
code is reviewed before it is committed. The benefit: far fewer bot handoffs,
one branch per item, and a clean commit history.

## Alternatives considered

- Keep the AM as the universal stage router: rejected — it preserves the
  communication cost this change exists to remove.
- Keep per-role session branches: rejected — review-before-commit needs one
  shared worktree, and one branch per item removes child-branch integration.
- Let specialists commit their own stages: rejected — the client wants one
  commit order and one commit owner per item.

## Consequences

- Positive: AM handoffs drop to one per item; one branch/worktree per item;
  the PM has one coherent commit history; client interaction is predictable.
- Negative / costs: the PM is a per-item bottleneck; the reviewer must review
  uncommitted worktree changes; a PM failure stalls the item.
- Follow-ups: tasks 2–5 in the intent note (user vs agent-invoked skills,
  Serena, `.mode.json`, extensibility) are out of scope; K95 only changes the
  Super-Agent role contract.
