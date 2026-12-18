# Dispatch execution (Orca commands)

The route lead is the scheduler; Orca is transport, never the truth source —
every Orca event is written back to `.osp/` files by the sending lead. Command
shapes are pinned to Orca 1.4.x; validate with `orca orchestration --help`
before first dispatch.

## Hard rules

- Item is `doing` on `.osp/kanban.md` with a primary document, passed framing
  gate, and checkable criteria.
- Role package at `roles/<id>/SOUL.md`; worklog at
  `.osp/roles/<id>/worklog.jsonl`.
- A slice Spec with `slice_of: K<n>` is not a separate work item (no own
  K, branch, or worktree); slice sessions follow `../../osp-tickets/SKILL.md`
  (fresh `--chat new` window per slice in the item worktree, serial, one
  writer, item verification).
- One work item: exactly one branch (`feat/`, `fix/`, `refactor/`, `exp/`, or
  `mvp/`) and one worktree; no per-role session branch and never reuse
  another item's worktree. Every handoff opens its own window (`--chat new`,
  `--item K<n>`).
- `Project dir:` in `.osp/plan.md` is the repo ground truth; dispatch without
  it is refused. Use the `orca worktree create` receipt path as-is; the
  receipt path is the placement of record.
- Orca does not bind a bot session's directory: `send --to bot:<name>` opens
  the chat in the bot's default workspace. Placement therefore travels in
  the brief — `--placement <receipt-path>` is required, and the receiving
  role starts with `cd <brief Working directory>` before any command
  ([ADR 2026-12-18](../../../docs/adr/2026-12-18-handoff-carries-placement.md)).
- New triggers drained (`osp_trigger.py list --item K<n> --status new`),
  latest thread events in the brief, `route=am|ticket` handled first. Bot
  handoff when the role has an Orca bot; a worker is not a substitute. No
  bot, or a bot that cannot be enabled: record `ROUTING_GAP`, stop, and
  report to the user.
- Prohibited: briefless dispatch; placement-less dispatch;
  router-to-specialist handoff; second item
  into a window; dispatch before `Project dir:`; `worker-start` replacing a
  bot handoff; per-role worktree on `main`; worker git writes
  (`add`/`commit`/`push`/`reset`/`checkout`/`--no-verify`); merging here
  (`../../osp-pr/references/merge.md`); Orca history as truth (files win).

## 1. Build the brief

```
python scripts/osp_brief.py --item K<n> --role <id> \
  --target "<one sentence>" --change "<specific behavior>" \
  --constraints "<conventions, prohibitions>" \
  --may-edit <path> [--may-edit <path>] \
  --evidence "<command + expected result>" \
  [--context .osp/context/<file>.md] \
  --placement <receipt-path> [--size T-small|T-medium|T-large] \
  --out .osp/briefs/K<n>-<id>.md
```

`--placement` is the absolute `orca worktree create` receipt path; the brief
renders it as `## Working directory` with the cd-first instruction.

Prefer worklog over documents: `.osp/context/manifests/<id>.json` (`role`
plus optional `tail`, `items`, `match`; ≤20 records, zero matches refused)
replaces the default last-five tail; repeatable `--context` excerpts fill
gaps. `osp_brief.py` refuses
missing role/SOUL.md/primary document (except T-small), non-`doing` items,
bad excerpts/manifests, oversized context, missing/relative/nonexistent
placement; never hand-write a brief.

## 2. Hand off

```
orca bot list
orca orchestration send --to bot:<name> --type handoff --item K<n> \
  --chat new --subject "<K<n> <stage> handoff>" \
  --body-file .osp/briefs/K<n>-<id>.md --json
```

`--type handoff` transfers control; `--chat new` opens the window. The chat
still starts in the bot's default workspace — the brief's `## Working
directory` is the placement carrier, and the receiving role cd-s there
before any command. Record the
returned chat/message/run/dispatch ids in the worklog.

## 3. Start the worker in the item worktree

When the handoff's role runs as an Orca worker:

```
orca worktree create --repo id:<repoId> --name K<n>-<slug> \
  --branch <work-item-branch> --json

orca orchestration worker-start --task <task> \
  --worktree path:<created-worktree-path> --agent <enabled-agent> \
  --item <n> --json
```

Start in the receipt's existing worktree with
`worker-start --worktree path:<path>`; keep the returned dispatch id.

## 4. Write back worker-start

```
python scripts/osp_events.py worker-start --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<task goal>" \
  --session <primary-doc> --worktree-id <created-worktree-path>
```

Appends the Orca session/worktree ids to the role worklog and writes
`dispatch=orca:run/<run>/dispatch/<dispatch>` into the board note.

## 5. Monitor

- `worker-show --dispatch <dispatch> --json`: a waiting worker
  (`observation.agentWait`) is healthy. `worker-read` for bounded output
  (store the cursor); `send --to dispatch:<dispatch>` for messages, never
  more than asked. Silence is not exit: `worker-show` distinguishes `lost`
  from `exited` before retry; never auto-retry irreversible operations.
- A worker `ask` goes to the sending lead: within authority,
  `orca orchestration reply` + `osp_events.py ask --authority within`;
  outside authority, a ticket (`--authority outside`), presented by the PM in
  delivery.
- Mid-run instructions: `osp_trigger.py ingest --item K<n> --kind instruction`
  (see Triggers in `../../osp-workflow/protocol.md`).

## 6. Write back worker-done

```
python scripts/osp_events.py worker-done --item K<n> --role <role> \
  --run <run> --dispatch <dispatch> --summary "<result>" \
  --commit <hash> --evidence "<real command output>" \
  --file <path> [--file <path>]
```

The line carries summary/files/commit/evidence; the board note records the
commit. Stopping without `worker_done` is an orphan, not a success. In the
delivery batch the PM commits after review, so worker-done carries evidence,
not a new commit.

## Parallel limits

- Delivery work is serial in the one item worktree; parallel writers mean
  decompose or split. Across items, attention slots are the limit. The
  same-file rule is a pre-check, not a lease: the merge gate re-checks the
  diff against the current integration head.
- After any merge, every other active branch targeting the same integration
  branch is stale; refresh it onto the new head before its first pass.

## Recovery

- On route-lead restart: `python scripts/osp_events.py recover`, then
  `orca orchestration run-list` / `worker-list`; adopt or close every orphan
  and correct recorded session ids and slots from files.
- Orca unavailable or a failed bot handoff: the item stays `blocked`,
  reported to the user — no sequential fallback, no worker substitute
  ([ADR 2026-12-16](../../../docs/adr/2026-12-16-orca-only-transport.md)).
