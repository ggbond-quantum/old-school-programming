---
id: spec-2026-12-11-pm-mode-split
type: spec
work_item: K100
status: accepted
owner: am
created: 2026-12-11
---

# Spec: PM SKILL mode split (Common / Direct / Relay)

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-11
- Status: accepted
- Traces to: client rework notes on the direct/relay workflow description;
  [K94 spec](2026-12-10-orca-native-placement-self-check.md);
  [K95 spec](2026-12-10-super-agent-worker-layer.md)

## Problem

`roles/pm/SKILL.md` mixes direct and relay duties inside one
"Delivery worker duties (both modes)" section, with mode branches embedded
mid-sentence. The relay router duties add a second list that overlaps it.
The client reworked the workflow itself (client decisions below).

## Decisions (client-confirmed)

| # | Decision |
|---|---|
| D1 | Restructure into three sections: **Common** (placement self-check, framing, requirement-artifact commit, review loop, handoff budget, PM-controlled commit batch, worklog, never self-accept), **Direct** (receive AM bot handoff; orca-handoff dispatch to specialist bots; submit branch merge request to am), **Relay** (osp_brief.py L0 sub-agents; merge branches). No mode-branch sentences inside Common. |
| D2 | Direct intake: router am commits the board row + plan.md change (intake commit, signed am). PM self-check covers worktree, kanban row, plan.md; anything missing → pm runs `/osp-triage` to create them (worktree path decided by Orca) and commits the change. |
| D3 | PM does not read other roles' packages before dispatch (each bot reads its own SOUL.md before working). Each stage bot signals completion to pm; pm dispatches the next stage on that signal. |
| D4 | Merge simplified: pm submits a branch merge request to am → am first-passes it and decides whether the client must approve (one-way door / P0 / scope change must ask; reversible may merge) → complete the merge. Relay has no am: pm first-passes and asks the client by the same rule, then merges. Never self-accept: reviewer and client gates stand. |
| D5 | Relay boot merges the former boot+intake steps: on confirmed relay, pm reads its role doc (SOUL.md), runs the self-check, and on missing pieces runs `/osp-triage` (board row, plan.md mode + `Project dir:`, worktree via Orca) and commits the change. |
| D6 | Reconcile the K94/K95 worktree wording per F2 before writing (read the K95 spec first; if K95 supersedes K94 placement, record it; else fix stale wording to self-check language). |

## Acceptance criteria

- [ ] AC1 pm SKILL has Common / Direct / Relay sections; Common carries no direct/relay branch sentences.
- [ ] AC2 Direct section states: AM bot handoff intake; orca-handoff dispatch; completion-signal-driven chain; no reading other role packages; merge request submitted to am.
- [ ] AC3 Relay section states: boot = SOUL.md + self-check + `/osp-triage` backfill + commit; osp_brief.py L0 serial chain; pm merges under the same approval rule.
- [ ] AC4 The K94-vs-K95 worktree wording conflict is resolved and stated in the SKILL text (with spec/decision-log note if superseded).
- [ ] AC5 Tests assert the three-section structure and the D2–D4 mechanics; full pytest passes.
- [ ] AC6 Only roles/pm/SKILL.md (+ tests + optional decision-log line) changes; cross-file findings are reported, not expanded in place.
