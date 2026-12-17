# OSP Implement Spec

A Spec with tickets is a **task graph** (`blocked_by` edges, a **frontier** of
ready tickets). This skill drives it to a reviewed `built` state; review,
commit, merge, and acceptance stay separate gates. `osp-build` is the entry
per ticket; implementers are bounded subagents.

## Inputs

The active Spec and its tickets with `blocked_by` edges; its `## UI design`
section when UI-bearing; SAD building-block and crosscutting views, change TRD,
area ADRs, `docs/CONTEXT.md` when present; board row, `.osp/plan.md`,
`.osp/capabilities.md`.

## Task graph and frontier

1. Build the `blocked_by` graph; the frontier is every ticket whose blockers
   are done, ordered by risk, dependency, and smallest runnable slice.
2. Recompute the frontier after each ticket; no work outside the graph or
   Spec.

Subagent communication carries pointers (Spec, ticket, research note, plan,
commit), never duplicated context.

## Execution model

- Orca is the only execution transport: the item's one worktree, sequential
  tickets, one writer per workspace; the worker lead commits the post-review
  batch on the item branch; only that branch merges to `main`, once at close.
  Orca unavailable: report the blocker and stop.
- A slice Spec (`slice_of: K<n>`) runs in the item's worktree on the
  item branch; one slice = one fresh engineer window (`--chat new`),
  serial, per `../../osp-tickets/SKILL.md`.
- No subagent capability: report the blocker and stop; no solo fallback.
- The worker lead owns board, commit requests, and batch; the engineer
  reports files and evidence and records its worklog via
  `scripts/osp_events.py`.

## Item-branch mode

With `slice_of: K<n>` the Spec is a slice of an item (T-medium,
T-large, or MVP); execution steps are owned by `osp-build` ("Item-branch
mode"), the session model by `../../osp-tickets/SKILL.md`. Ticket deltas:

- All tickets land on the one item branch (`feat/K<n>-<slug>`,
  `fix/K<n>-<slug>`, or `mvp/K<n>-<slug>`); no per-slice merge, no per-ticket
  worktree.
- Run the item verification after each ticket; the worker lead commits the
  post-review batch and returns the item to `review`.

## Refactor lane mode

Lane steps: `implement-refactor.md` (dispatched by `osp-build`, "Consumer
modes"). Tickets are expand -> migrate
-> contract batches on the one item branch (no child Ks); run the baseline
verification after each ticket; return the item to `review` after the last
batch.

## Implementer brief

Bounded: ticket and Spec; files to read and files it may change; acceptance
and required evidence; pre-agreed TDD seams; forbidden: new dependencies,
out-of-scope refactors, other tickets, commits. Report files and evidence to
the worker lead.

## Per-ticket loop

1. Pick a frontier ticket; confirm its brief and seams.
2. Implement with the `osp-build` TDD loop (`references/tdd.md`), one vertical
   slice at a time; refactor lane uses the behavior baseline. UI, game-engine,
   game-asset, and 3D tickets implement the confirmed Spec `## UI design` and
   verify its revert paths and budgets with evidence.
3. Run typecheck and the ticket's tests; full suite when shared behavior is
   touched.
4. Report files and evidence; the lead writes the commit request after review
   and executes the batch.
5. Review the ticket diff with an independent review subagent when available.
6. Keep the ticket in the item's one worktree and re-run its verification. No
   per-ticket merge exists; item-branch mode applies for a slice Spec.
7. Recompute the frontier; repeat until no tickets remain.
8. Run `/osp-code-review` on the item worktree; fix in-change issues in a
   single implementer pass.
9. Report ticket states and evidence; close-out (board `review` / plan
   `built`) follows `osp-build`.

## Failure and stop rules

- Blocked ticket: record the reason, keep it out of the frontier. Stale base:
  refresh the worktree, re-run verification. Intent gap: return to the Spec.
  Failing verification: report the output and cause; no workaround.
- Shared failure rules: `osp-build` and
  `references/execution-discipline.md`. No self-selected backlog, no work
  outside the Spec.

## Boundaries

- No `done`, no push, no merge to `main`; acceptance is a separate gate.
- No architecture, product, or UI design decisions; confirmed UI details live
  in the Spec `## UI design` and gaps return to the PM.
- No unbounded briefs, no duplicated context.

## Done and evidence

- Every ticket done or explicitly blocked with a reason; frontier empty or
  explained; full suite and review loop passed in the item worktree.
- Item-branch mode: item verification passed; the worker lead records the batch
  commit range and sets board `review` / plan `built`; no criterion marked
  done.
- Evidence: ticket states, batch commit hashes, test counts, review findings,
  deferred items, frontier history.