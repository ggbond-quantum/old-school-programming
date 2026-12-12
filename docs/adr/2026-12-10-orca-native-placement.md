---
id: adr-2026-12-10-orca-native-placement
type: adr
status: accepted
date: 2026-12-10
deciders: client, am
supersedes: adr-2025-12-05-role-package-soul-and-context-injection (placement sections only; see decision log)
---

# ADR: Orca-native placement and the placement self-check

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

## Context

Orca is worktree-native: every task gets its own git worktree with its own
branch, files, and agent terminals; branch and worktree are created together
(`orca worktree create`, explicit Branch name supported); placement follows
Orca's project settings, which the client points at a D: workspace base.
The OSP contract written before this was understood (K89/K90/K91 era) forced
handoffs to run worktree-less in the project path, demanded a client-confirmed
same-drive `Worktree root:`, pinned `worktree-base-path` to it, refused the
C: default, and called any path outside that root a placement failure.

## Decision

1. A work item maps to one Orca workspace (worktree) whose branch is the
   work-item branch `feat/K<n>-<slug>`; placement is decided by Orca and OSP
   follows the `orca worktree create` receipt without second-guessing drives
   or roots.
2. Every role that receives a stage runs the placement self-check: verify the
   session maps to the item (repo + branch); missing worktree or branch → ask
   the user before creating; wrong checkout → switch or ask; record the
   outcome in the worklog. Direct mode additionally has the AM bot pre-create
   the item workspace as an optimization; relay mode relies on the self-check
   alone.
3. The OSP-side path contract (`Worktree root` record + same-drive rule +
   base-path pinning + C: refusal + root-escape failure) is removed.
   `Project dir:` stays recorded as the repo ground truth; no commit on main.

## Options considered

| Option | Verdict |
|---|---|
| Keep the OSP Worktree-root contract, add worktree support inside it | Rejected: duplicates Orca's placement settings and breaks the client's D: workspace base. |
| Always auto-create the missing worktree/branch in the self-check | Rejected by client: creation must be a user decision. |
| Keep "handoff has no worktree, work in the project path" | Rejected: contradicts Orca's worktree-native model (bots bind to worktrees). |
| Per-mode placement rules (direct vs relay written separately) | Rejected: one shared self-check covers both and survives the absence of an AM in relay. |

## Consequences

- OSP no longer validates worktree paths; misplacement surfaces through Orca's
  own receipts and UI instead of an OSP refusal.
- Creation of a worktree/branch becomes a user-gated step (attention rule:
  irreversible-ish setup asks first).
- The K89/K90 placement tests are rewritten; K91 stop rules are untouched.
