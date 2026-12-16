# Orca adapter (the only multi-agent adapter)

OSP has no interaction modes. The host agent runs the workflow. When Orca is
available, it is the only supported multi-agent adapter; when it is not, the
same chain runs in one host session and no mode label is recorded.

## Placement

- One work item = one Orca workspace/worktree = one branch
  `feat/K<n>-<slug>`.
- The AM creates the workspace before the PM handoff and records the receipt.
- The PM and every specialist work in that worktree; a specialist never creates
  a second workspace for the same item.

## Handoffs

- AM -> PM: `orca handoff` with a bounded brief (goal, evidence, files, stop
  condition).
- PM -> specialist: `orca handoff` with the same brief shape.
- One session window handles one work item: every handoff opens its own window
  (`--chat new`) with the item id; never deliver a second item into an existing
  window.
- A failed handoff is not retried through a worker shell; stop and report the
  failure.
- If Orca is unavailable, the host runs the stage itself; this is a fallback,
  not a mode.

## Events and triggers

- `.osp/triggers.jsonl` and `.osp/events.jsonl` remain the durable intake.
  Orca notifications are transport, not a second state store.
- The AM drains `route=am|ticket` triggers and opens attention tickets; a bot
  never opens a ticket directly.

## Presentation

- Delivery questions: the PM presents.
- Router questions (merge, branch, blocked item): the AM presents.
- A specialist's prepared round is presented verbatim with
  `presented_by` / `proxy: true`. There is no relay role.

## Prohibitions

- No `client_interaction` field and no `direct`/`relay` mode.
- No PM-as-router duplication; the AM is always the router.
- No invented Orca receipt; read the tool receipt.
- No new adapter without a new ADR.
