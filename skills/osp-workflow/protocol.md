# OSP shared stage contract

> Shared contract, not a skill. Owns the stage pipeline every delivery route
> follows; routes declare only their stage-specific gates. The chain is
> **router -> PM**, then **PM -> specialist**.

## Shared stage pipeline

Every delivery route (Feature, Bug, Experiment, MVP) runs these steps unless
it explicitly opts out:

1. **Intake and placement** — triage records type/size/owner; framing gate and
   capability routing pass; the router pre-creates the item branch
   (`feat/K<n>-<slug>`) and one worktree before the PM handoff — one delivery
   work item = one branch = one worktree.
2. **Problem definition** — the worker lead runs `osp-problem-definition` as
   the single client interface (batched grill rounds, eight-category census);
   a detailed request is evidence, not confirmation. A skip request is a
   recorded risk; the stage stays `blocked`.
3. **Design** — the design specialist produces the artifact the route requires
   (TRD/SAD, algorithm note, or protocol); the requirement commit lands before
   design starts (`delivery-git.md`).
4. **Implementation** — the engineer delivers runnable steps with real
   evidence, TDD where the route requires it. During implementation, wake
   `ui-designer` when the request touches user interfaces, 3D modeling, or
   game assets.
5. **Review** — an independent reviewer reviews the uncommitted worktree
   against the requirement commit; Blocker/High returns batched findings to
   the producing worker. No self-review (`review.md`).
6. **Commit batch** — after the reviewer passes, the PM runs the post-review
   batch in `delivery-git.md` order; one request per commit, each naming its
   producing role. Workers do not commit.
7. **Merge and accept** — the router merges after the client approves the
   merge ticket (below); the PM never merges.
8. **Writeback** — board, state, worklog, and docs index are reconciled
   (below).
9. **Close** — the done gate and parent reconciliation run (below).

## Capability routing

Before dispatch, the router reads `.osp/capabilities.md` (from
`scripts/osp_capabilities.py`; entries carry name/description and a
`required|optional` mark) and matches the stage's capabilities. Missing
required capability: `BLOCKED: missing` — blocked until installed or waived
by the route. Serena is optional:
when present, symbol queries precede whole-file reads
(`skills/serena/SKILL.md`); the fallback is file reads + grep.

## Merge and accept

- The router is the only merger; the worker lead's done signal precedes the
  merge request.
- The client approves the merge ticket; the router runs
  `scripts/osp_merge_gate.py check`, then merges `--no-ff` locally. No
  self-merge, no merge without the approved ticket.

## Writeback and close

- The commit gate derives delivery worklog records and board done notes;
  decision records go through `scripts/osp_events.py`, which refreshes the
  docs index on merge; the router runs `osp_docs_index.py check` at
  checkpoints.
- The router closes the board row only after the client's accepting result
  and writeback; state and worklog agree with the board.

## Done gate and parent

- A child (`parent: K<n>`) closes only after the parent verifies its slice;
  the parent's criteria stay authoritative (slice rules:
  `../osp-tickets/SKILL.md`).
- The parent closes only when every child is done and its own `- [ ]`
  criteria are checked.