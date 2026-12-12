---
id: adr-2026-12-09-pm-front-relay
type: adr
work_item: K93
status: accepted
supersedes: null
owner: am
created: 2026-12-09
---

# ADR: PM Foreground in Relay; AM as the Direct-Mode Front

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

## Context

In a single-agent host such as Trae, the main agent is the only one that can
invoke the host Q&A card and spawn sub-agents; a dispatched sub-agent cannot
spawn further sub-agents. The current contract loads the AM as the account
entry and process owner in both modes, and in `relay` the specialist prepares a
round that the AM presents. The client wants the product manager to be the
single-agent foreground: PM talks to the client directly, and architect,
engineer, and reviewer are PM-called sub-agents.

Worktrees are an L1/Orca concept today: `osp-dispatch` creates a session
worktree with `orca worktree create`; L0 dispatches one self-contained brief at
a time in the same working directory. The work-item branch is created by the
AM before dispatch. If PM becomes the relay foreground, the AM role is absent
and its duties need an owner.

## Decision

1. **Front role by mode.** `direct` (multi-agent) keeps the AM as the router,
   scheduler, and account entry. `relay` (single agent) makes the PM the
   foreground and account entry. The front role is the presenting persona for
   its mode.
2. **PM carries the AM process duties in relay.** PM runs triage, writes the
   board/plan/state, schedules attention, creates the working branch, builds
   L0 briefs, dispatches sub-agents, does the commit/merge first pass, executes
   the merge after client approval, and closes the item. Mechanical checks stay
   in `osp_commit_gate`, `osp_merge_gate`, and the scripts; the reviewer and the
   client gates stay independent. PM never accepts its own work.
3. **Worktrees are conditional.** Relay defaults to no worktree: PM creates or
   switches the work-item branch and runs sub-agents serially in the same
   working directory. A worktree is created only when parallel writers need
   isolation (for example T-large children), under the `Worktree root` recorded
   in `.osp/plan.md`; PM creates it, merges it, and cleans it.
4. **Presentation follows the front role.** In `relay`, PM presents its own
   rounds (`proxy: false`) and presents a non-front role's prepared round
   verbatim (`presented_by: pm`, `proxy: true`). In `direct`, the owning role
   presents in its own channel; the AM does not relay.
5. **Approval and merge.** The front role does the scope/evidence first pass and
   executes the merge after the client approves. Commit and merge gates remain
   script-enforced; the reviewer is independent; the client owns acceptance.
6. **AM stays for direct.** The AM role remains the Orca/multi-agent front and
   process owner; its package notes that PM carries those duties in relay.
7. **Triage follows the front role.** The front role runs triage and records
   the item, the mode, and the project dir/worktree root in its own worklog (PM in
   relay, AM in direct).

## Consequences

- `osp-workflow` stage 0 loads the front role (PM in relay, AM in direct), not
  always the AM; later stages name the front role for dispatch, first pass,
  merge, and close.
- `osp-triage`, `osp-attention`, `osp-merge`, and `osp-watchdog` generalize
  process duties from the AM to the front role.
- `osp-dispatch` is direct/L1 only; relay uses `osp_brief.py` and an L0
  sub-agent, with no worktree by default.
- The relay presenter is PM, not the AM; the `presented_by`/`proxy` fields and
  the K86/K87 contract are amended accordingly.
- Separation of duties is preserved by the independent reviewer, the client
  acceptance gate, and the script gates, not by a second foreground persona.
