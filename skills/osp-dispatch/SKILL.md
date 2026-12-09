---
name: osp-dispatch
description: 'Dispatch a work item to an Orca worker in L1: build a bounded brief, create a run and task, place a worktree, start the worker, and write every event back to files. Use when the direct-mode front role is ready to send an approved brief to an execution role.'
---

# OSP Dispatch (L1)

The direct-mode front role remains the scheduler; Orca is the transport, never
the truth source. Every Orca event is written back to `.osp/` files by the
front role.

In `relay` (single-agent) this skill is not used: the front role PM builds an
L0 brief with `scripts/osp_brief.py` and calls a sub-agent directly, with no
worktree by default.

## Preconditions

- The item is `doing` on `.osp/kanban.md` with a primary document.
- The framing gate passed; the primary document has checkable criteria.
- The role package exists at `roles/<id>/` — `SOUL.md` + `role.toml` +
  `SKILL.md`; its worklog is `.osp/roles/<id>/worklog.jsonl`.
- The item does not carry `parent: K<n>`. Parent-branch mode has no worktree or
  ticket-level merge; use `osp-implement-spec` on the parent branch instead.
- The work-item branch exists (`feat/`, `fix/`, `refactor/`, `algo/`, `exp/`, or
  `mvp/`); the front role creates it from `main`/`master` before the first
  dispatch. Never base a ticket worktree on `main` directly.
- `Work dir:` and `Worktree root:` are recorded in `.osp/plan.md` as absolute
  paths. A dispatch without both is refused; never infer `Work dir:` from the
  cwd or the repository root. The worktree root must be on the same drive,
  outside the repository working tree.
- The Orca project setup pins `worktree-base-path` (JSON `worktreeBasePath`) to
  that worktree root or a subdirectory of it. Verify with `orca project setups
  --json`; if it is missing or differs, set it with `orca project setup-update
  --setup <id> --worktree-base-path <worktree-root>` before the first dispatch.
  The default `%USERPROFILE%\orca\workspaces` root on C: is refused unless it
  is the confirmed worktree root.
- The item's new triggers are drained (`osp_trigger.py list --item K<n> --status
  new`) and the latest thread events are in the brief; `route=am|ticket`
  triggers are handled before dispatch.
- This skill is for L1 workers only. When `client_interaction: direct` and the
  role has an Orca bot, stop: deliver a direct-mode handoff with
  `orca orchestration send --to bot:<name> --type handoff --item K<n> --chat
  new --subject ... --body-file <brief> --json`. A worker is not a substitute.
  If the role has no Orca bot, record `ROUTING_GAP` and stop; do not start a
  worker.
- One writer per worktree; never dispatch two tasks that touch the same file.
- Validate the installed Orca surface with `orca orchestration --help` before the
  first dispatch of a session; the command shapes below are pinned to 1.4.x.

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

## 2. Create the run and task

```
orca orchestration run-create --objective "<item + goal>" --json
orca orchestration task-create --run <run> --spec-file <brief> \
  --task-title "<item> <role>" --json
```

One Run may host several tasks of the same work item. Record the returned
`run` and `task` ids; they are the keys for every later command.

## 3. Create the session branch and start the worker

Every dispatch gets one child branch for exactly one bot session window; never
reuse a branch for another session.

```
orca worktree create --repo id:<repoId> --name <item>-<role>-s<n> \
  --branch <work-item-branch>/<role>-s<n> \
  --base-branch <work-item-branch> --json

orca orchestration worker-start --task <task> \
  --worktree path:<created-worktree-path> --agent <enabled-agent> \
  --item <n> --json
```

`<work-item-branch>` is the item's own branch (`feat/K<n>-<slug>`,
`fix/K<n>-<slug>`, `refactor/K<n>-<slug>`, `algo/K<n>-<slug>`,
`exp/K<n>-<slug>`, or `mvp/K<n>-<slug>`), never `main`. The child branch
integrates back into that branch; only the work-item branch merges to `main` at
close.

Read the created worktree path from the `orca worktree create` receipt before
starting the worker. It must be under `Worktree root:` and outside the
repository working tree. Start the worker in that existing worktree with
`worker-start --worktree path:<path>`. A path outside `Worktree root:` is a
placement failure — stop, remove the stray worktree, fix the `worktree-base-path`,
and create the branch again. `new-child` and `new-top-level` are prohibited for
dispatch: they nest under the caller bot's own workspace, which is how a C: bot
home leaks worktrees onto C:.

The worker-start receipt returns the dispatch id; keep it. A new session for the
same bot gets a new `s<n>` child branch; the previous branch is never reused.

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
- A worker `ask` follows the direct front role's authority boundary: within
  authority answer with `orca orchestration reply` and record it
  (`osp_events.py ask --authority within`); outside authority open a ticket
  (`--authority outside`). In `direct` mode an outside-authority question may be
  presented by the worker in its own bot Home/chat; the worker writes the answer
  to the note/worklog and its ticket events.
- A new instruction while the worker runs is ingested with `osp_trigger.py
  ingest --item K<n> --kind instruction`; the front role queues it on the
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

## Parallel limits

- About four workers per work item; start the rest as others return.
- Across work items, the attention slots are the limit, not the agent count.
- The document line and the coding line may run in parallel; inside one module,
  one writer.
- The same-file rule is a pre-check, not a lease: the merge gate re-checks the
  diff against the current integration head.
- After any merge, every other active branch targeting the same integration
  branch is stale; refresh it onto the new head before its first pass.

## Recovery

- On front-role restart run `python scripts/osp_events.py recover`, then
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

- No dispatch without a brief. No client contact from a worker in `relay`; in
  `direct` a worker presents only its own domain questions in its bot Home/chat
  and writes the exchange to files.
- No dispatch before `Work dir:` and `Worktree root:` are recorded and the
  project `worktree-base-path` is inside the worktree root.
- No `worker-start` as a substitute for a direct-mode bot handoff; a failed
  handoff stops the item.
- No `new-child` or `new-top-level` worktree selector on `worker-start`; create
  the session branch with `orca worktree create` first.
- No branch reuse across bot sessions; integrate the child branch into the
  work-item branch and release its worktree when the session ends.
- No dispatch of an item with `parent: K<n>`; parent-branch mode owns it.
- No ticket worktree based on `main`; use the work-item branch.
- No worker start while the project `worktree-base-path` is unset or on another
  drive than the repository; no worktree under `%USERPROFILE%\orca\workspaces`
  when the repository lives elsewhere.
- No worker `git add`, `commit`, `push`, `reset`, `checkout`, or `--no-verify`.
- No merging here — that is `/osp-merge`.
- No treating Orca history as truth; files win.
