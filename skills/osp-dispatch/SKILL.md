---
name: osp-dispatch
description: '[Process & team] The lead dispatch duty: run the worktree and branch placement self-check, then execute the Orca handoff and worker dispatch with write-back. Use before the router->PM handoff, before any specialist dispatch, and when receiving an Orca handoff.'
---

# OSP Dispatch

## Trigger

- The AM before the router->PM handoff; the PM before any specialist
  dispatch; any role receiving an Orca handoff before stage work.
- Not for triage grading (`osp-triage`), ticket attention (`osp-attention`),
  or the merge gate (`osp-pr`).

## Procedure

Exactly two parts: the placement self-check, then dispatch execution.

### Part 1 — Placement self-check (required)

Worktree + branch = the bot's work area. Every role receiving an Orca
handoff runs this check before any stage work. Orca opens a bot chat in
the bot's default workspace, not the item worktree — so step 0 is the
cd. Run the mechanical checker first; a failure blocks dispatch:

```
cd <brief's ## Working directory>
python scripts/osp_dispatch_check.py --item K<n> --worktree <receipt-path>
```

1. Workspace maps to the item: correct repository and work-item branch
   (`feat|fix|refactor|exp|mvp/K<n>-<slug>`), never `main`.
2. `Project dir:` in `.osp/plan.md` is the repo ground truth; dispatch
   without it is refused. Use the `orca worktree create` receipt path
   as-is; the receipt path is the placement of record.
3. Missing worktree/branch: ask the user whether to create it with
   `orca worktree create` (workspace `K<n>-<slug>`, explicit branch); never
   create silently. Wrong checkout: `cd` to the brief's `## Working
   directory` (the receipt path); ask the user only when that path does
   not exist.
4. Record the outcome in the role worklog; the router pre-creates, this
   self-check is the fallback.

### Part 2 — Dispatch execution (Orca commands)

The route lead is the scheduler; command shapes are pinned to Orca 1.4.x —
validate with `orca orchestration --help` before first dispatch. The full
contract — transport never the truth source, write-back to `.osp/`, hard
rules, command shapes, parallel limits, recovery — is
`references/execution.md`; the six steps:

1. **Brief**: `python scripts/osp_brief.py --item K<n> --role <id>` with
   target/change/constraints/may-edit/evidence and the required
   `--placement <receipt-path>` (the absolute `orca worktree create` path,
   rendered as the brief's `## Working directory`); it refuses missing
   role/SOUL.md/primary document (except T-small), non-`doing` items, bad
   excerpts/manifests, oversized context, placement-less/relative/absent
   paths — never hand-write a brief. New
   triggers drained (`osp_trigger.py list --item K<n> --status new`), latest
   thread events in the brief, `route=am|ticket` handled first; no bot or a
   bot that cannot be enabled: record `ROUTING_GAP`, stop, and report to
   the user.
2. **Handoff**: `orca orchestration send --to bot:<name> --type handoff
   --item K<n> --chat new` with the brief as `--body-file`; record the
   returned chat/message/run/dispatch ids in the worklog.
3. **Worker start**: `orca worktree create` for the item branch, then start
   in the receipt's existing worktree — `worker-start --worktree path:<path>`
   keeps the returned dispatch id.
4. **Write back worker-start**: `python scripts/osp_events.py worker-start`
   appends the Orca session/worktree ids to the role worklog and the board
   `dispatch=orca:run/<run>/dispatch/<dispatch>` note.
5. **Monitor**: `worker-show` / `worker-read` / `send --to dispatch:<id>`;
   a worker `ask` goes to the sending lead (within authority: reply; outside:
   a ticket, presented by the PM in delivery). Mid-run instructions:
   `osp_trigger.py ingest --item K<n> --kind instruction`.
6. **Write back worker-done**: `python scripts/osp_events.py worker-done`
   with summary/files/commit/evidence; stopping without `worker_done` is an
   orphan, not a success. In the delivery batch the PM commits after review,
   so worker-done carries evidence, not a new commit.

A slice Spec with `slice_of: K<n>` is not a separate work item; slice
sessions follow `../osp-tickets/SKILL.md`.

## Gates

- Shared stage pipeline, handoff links, and budgets:
  `../osp-workflow/protocol.md`.
- Commit contract: `../osp-workflow/delivery-git.md`.
- Intake and grading: `../osp-triage/SKILL.md`; attention tickets and slots:
  `../osp-attention/SKILL.md`.
- The placement check passed and its outcome is in the role worklog before
  any dispatch; every dispatch carries a brief and a write-back.

## Stop

- Stop on `ROUTING_GAP`, a failed placement check, or Orca unavailable; the
  item stays `blocked` and the blocker is reported to the user.
- Hard bot constraint: if the target role's bot is missing or cannot be
  enabled, record `ROUTING_GAP`, stop, and report to the user; a worker is
  not a substitute.
- No silent worktree/branch creation, no briefless dispatch, no
  placement-less dispatch, no worker substitute for a bot handoff.
- Never self-accept.
