---
name: osp-dispatch
description: 'Dispatch a delivery work item in direct mode: hand the item from the router to the PM worker lead, or a stage from the PM to a specialist. Build a bounded brief, use the one item worktree, and write every Orca event back to files. Use when the router or worker lead is ready to send an approved brief.'
---

# OSP Dispatch (direct mode)

The route lead remains the scheduler; Orca is the transport, never the truth
source. Every Orca event is written back to `.osp/` files by the sending lead.

`direct` delivery has exactly two handoff links: **router -> PM** and **PM ->
specialist**. The router never hands a delivery stage to a specialist. In
`relay` (single agent) this skill is not used: the PM builds an L0 brief with
`scripts/osp_brief.py` and calls a sub-agent directly.

## Preconditions

- The item is `doing` on `.osp/kanban.md` with a primary document.
- The framing gate passed; the primary document has checkable criteria.
- The sending lead is correct: the router sends only to the PM; the PM sends
  only to a specialist. A specialist is never the router's target.
- The role package exists at `roles/<id>/` — `SOUL.md` + `role.toml` +
  `SKILL.md`; its worklog is `.osp/roles/<id>/worklog.jsonl`.
- The item does not carry `parent: K<n>`. Parent-branch mode has no separate
  worktree or ticket-level merge; use `osp-implement-spec` on the parent
  branch instead.
- The item has exactly one branch (`feat/`, `fix/`, `refactor/`, `exp/`, or
  `mvp/`) and one worktree. The router creates both in `direct` before the PM
  handoff; the PM creates the branch in `relay`. Never base the work on `main`
  directly and never open a per-role session branch.
- `Project dir:` (the project path) is recorded in `.osp/plan.md` as the repo
  ground truth; a dispatch without it is refused, and it is never inferred
  from the cwd or the repository root. Worktree placement follows Orca's own
  project settings: read the created worktree path from the
  `orca worktree create` receipt and use it as-is. OSP never second-guesses
  drives, roots, or base paths.
- The item's new triggers are drained (`osp_trigger.py list --item K<n> --status
  new`) and the latest thread events are in the brief; `route=am|ticket`
  triggers are handled before dispatch.
- When `client_interaction: direct` and the target role has an Orca bot, use
  the direct-mode handoff below. A worker is not a substitute for a bot
  handoff. If the role has no Orca bot, record `ROUTING_GAP` and stop.
- One writer per worktree; never dispatch two stages that touch the same file.
- Validate the installed Orca surface with `orca orchestration --help` before
  the first dispatch of a session; the command shapes below are pinned to
  1.4.x.

## 1. Build the brief

```
python scripts/osp_brief.py --item K<n> --role <id> \
  --target "<one sentence>" --change "<specific behavior>" \
  --constraints "<conventions, prohibitions>" \
  --may-edit <path> [--may-edit <path>] \
  --evidence "<command + expected result>" \
  [--context .osp/context/<file>.md] [--context .osp/context/<file>.md] \
  [--placement "worktree:<path>"] [--size T-small|T-medium|T-large] \
  --out .osp/briefs/K<n>-<id>.md
```

The brief embeds the role package SOUL-first (SOUL.md → role.toml → SKILL.md).
**Prefer worklog entries over documents when assembling context**: select
records via the injection manifest at `.osp/context/manifests/<id>.json` (an
object with `role` and optional parallel `worklog` selectors — `tail`,
`items`, `match`; ≤20 records, zero matches refused); a selection replaces
the default last-five tail. Records render with evidence and their `files`
paths. Documents only fill what the log cannot answer — pass those as
repeatable `--context` excerpts. The builder refuses a missing role, a
missing SOUL.md, a missing primary document (except T-small), a non-`doing`
item, an out-of-`.osp/context/` excerpt, an invalid or over-budget manifest,
and an oversized context. Never hand-write a brief that skips these checks.

## 2. Hand off (preferred) or create the run and task

Direct-mode handoff:

```
orca bot list
orca orchestration send --to bot:<name> --type handoff --item K<n> \
  --chat new --subject "<K<n> <stage> handoff>" \
  --body-file .osp/briefs/K<n>-<id>.md --json
```

`--type handoff` makes the bot take over; `--chat new` opens the session
window. Record the chat and message ids in the worklog.

If the delivery setup runs the role as an Orca worker instead, create a run and
one task:

```
orca orchestration run-create --objective "<item + goal>" --json
orca orchestration task-create --run <run> --spec-file <brief> \
  --task-title "<item> <role>" --json
```

One Run may host several tasks of the same work item. Record the returned
`run` and `task` ids; they are the keys for every later command.

## 3. Start the worker in the item worktree

The work item owns one worktree created with `orca worktree create`. Do not
create a per-role session branch; never reuse another item's worktree.

```
orca worktree create --repo id:<repoId> --name K<n>-<slug> \
  --branch <work-item-branch> --json

orca orchestration worker-start --task <task> \
  --worktree path:<created-worktree-path> --agent <enabled-agent> \
  --item <n> --json
```

`<work-item-branch>` is the item's own branch (`feat/K<n>-<slug>`,
`fix/K<n>-<slug>`, `refactor/K<n>-<slug>`, `exp/K<n>-<slug>`, or
`mvp/K<n>-<slug>`), never `main`. Read the created worktree path from the receipt; the receipt path is the
placement of record. Start the worker in that existing worktree with
`worker-start --worktree path:<path>`. `new-child` and `new-top-level` are prohibited: they nest under
the caller bot's own workspace instead of the receipt's worktree.

The worker-start receipt returns the dispatch id; keep it.

## 4. Write back worker-start

```
python scripts/osp_events.py worker-start --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<task goal>" \
  --session <primary-doc> --worktree-id <created-worktree-path>
```

This appends the Orca session id and the worktree id to the role worklog and
writes `dispatch=orca:run/<run>/dispatch/<dispatch>` into the board note.

## 5. Monitor

- `orca orchestration worker-show --dispatch <dispatch> --json` — state and
  `observation.agentWait`; a waiting worker is healthy, not failed.
- `orca orchestration worker-read --dispatch <dispatch> --source auto --limit <n>`
  — bounded output; store the cursor with the dispatch id.
- `orca orchestration send --to dispatch:<dispatch> --subject "..." --body "..."` —
  handoff or question; never more than the worker asked for.
- A worker `ask` goes to the sending lead: within authority answer with
  `orca orchestration reply` and record it (`osp_events.py ask --authority
  within`); outside authority open a ticket (`--authority outside`). In a
  delivery item the PM presents it to the client; a specialist never opens its
  own client channel.
- A new instruction while the worker runs is ingested with `osp_trigger.py
  ingest --item K<n> --kind instruction`; the sending lead queues it on the
  thread and sends a bounded message. A scope change opens a ticket; the worker
  is not killed.
- Silence and elapsed time are not proof of exit; use `worker-show` to
  distinguish `lost` from `exited` before any retry. Never auto-retry an
  irreversible operation.

## 6. Write back worker-done

```
python scripts/osp_events.py worker-done --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<result>" \
  --commit <hash> --evidence "<real command output>" \
  --file <path> [--file <path>]
```

The line carries summary/files/commit/evidence; the board note records the
commit. A worker that stops without `worker_done` is an orphan, not a success.
In the delivery batch flow, the worker reports files and evidence; the PM
commits after review, so a worker-done carries the evidence, not a new commit.

## Parallel limits

- Delivery work is serial in the one item worktree. Parallel writers are not
  the default; a route that needs them is a signal to decompose or split.
- Across work items, the attention slots are the limit, not the agent count.
- The same-file rule is a pre-check, not a lease: the merge gate re-checks the
  diff against the current integration head.
- After any merge, every other active branch targeting the same integration
  branch is stale; refresh it onto the new head before its first pass.

## Recovery

- On route-lead restart run `python scripts/osp_events.py recover`, then
  `orca orchestration run-list` / `worker-list`; adopt or close every orphan and
  correct the recorded Orca session ids and slots from files.
- If Orca is unavailable run
  `python scripts/osp_events.py recover --orca-unavailable --note "<reason>"`,
  mark `L0` in `.osp/state.md`, run sequentially, and reconcile when Orca
  returns. The attention protocol is unchanged.
- L0 recovery is not a direct-mode fallback: when a bot handoff fails, stop the
  item (`blocked`) and report; never run sequentially or start a worker in its
  place.

## Prohibitions

- No dispatch without a brief.
- No router-to-specialist handoff; the router sends only to the PM.
- No dispatch before `Project dir:` is recorded; worktree placement follows the
  `orca worktree create` receipt, never a second-guessed drive or root.
- No `worker-start` as a substitute for a direct-mode bot handoff; a failed
  handoff stops the item.
- No per-role session branch, no branch reuse, and no `new-child` or
  `new-top-level` worktree selector; the item has one branch and one worktree.
- No dispatch of an item with `parent: K<n>`; parent-branch mode owns it.
- No per-role worktree based on `main`; the item has one branch and one
  worktree.
- No worker `git add`, `commit`, `push`, `reset`, `checkout`, or `--no-verify`.
- No merging here — that is `/osp-merge`.
- No treating Orca history as truth; files win.
