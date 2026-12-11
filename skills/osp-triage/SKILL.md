---
name: osp-triage
description: '[Process & team] Route-lead intake triage and dispatch: classify a request into one of the seven work types, set family, size, decision class, attention budget, links, and capabilities, create the work item, and hand an approved brief to the PM or a stage to a specialist in direct mode. Use when the router or PM receives a new request, or when an approved item is ready to dispatch.'
---

# OSP Triage

The route lead runs triage before any specialist starts. It answers one
question: **what kind of work item is this, who owns the next stage, and what
does the client have to decide?** The route lead is the router (`am`) for
delivery in `direct`, the PM for delivery in `relay`, and the decision lead
(`architect` / `algo-designer`) for an architecture/algorithm item the user
starts directly.

## Inputs

- The request, verbatim
- `.osp/kanban.md`, `.osp/inbox.jsonl`, `.osp/state.md`
- `.osp/capabilities.md`
- Existing primary documents and links

## Steps

0. **Project directory** — read `Project dir:` from `.osp/plan.md`. If it is
   missing, ask the client and stop; do not create `K<n>` until the absolute
   path is recorded. Record it in the triage worklog line.
1. **Classify the type** (one of seven):

| Type | Family | Default primary doc | Framing specialist |
|---|---|---|---|
| feature | delivery | Spec | pm |
| bug | delivery | Spec (T-small: `.osp/plan.md`) | pm |
| refactor | delivery | Refactor Spec | architect + pm |
| experiment | evidence | Spec | by parent: Algorithm → algo-designer; Bug diagnostic → engineer; Feature/standalone → pm |
| architecture | decision | ADR (+ SAD update / change TRD) | architect (user-initiated decision lead) |
| algorithm | decision | Algorithm Note | algo-designer (user-initiated decision lead) |
| mvp | delivery | Parent Spec (+ PRD / SAD / TRD / ADR) | pm |

A delivery item is created by the router and led by the PM worker lead; an
architecture/algorithm item is started by the user with the decision lead and
has no router or worker lead above it.

2. **Set the size**: T-small / T-medium / T-large, per `docs/README.md`.
   Feature, Bug, Experiment, and Refactor use their five-signal rubrics in
   `triage.md`; Architecture and Algorithm use the generic size. An MVP is
   always T-large and has no size rubric. A Bug also records severity
   P0/P1/P2; an Experiment also records mode `diagnostic` or `validation`.
3. **Set the decision class**:
   - one-way: schema/migration, deletion, public API, new dependency, security,
     scope change, or a refactor target that removes a widely used seam or
     crosses a module boundary.
   - two-way: implementation choices, local reversible refactors, test
     structure.
4. **Set the attention budget** (human touches):

| Type | Framing | Decision | Merge | Acceptance | Total |
|---|---|---|---|---|---|
| feature | 1–3 / 1–5 / 1–10 (by tier) | 0–2 | 1 | 1 | T-small 3–5; T-medium 3–9; T-large 3–14 |
| bug (T-small / T-medium) | 1 (batchable) | 0 | 1 (batchable) | 1 (T-small batch) | 2–3 |
| bug (T-large) | 1 | 1 | 1 | 1 | 3–4 |
| refactor (T-small) | 0 | 0 | 1 | 0 | 1 |
| refactor (T-medium) | 1 | 0 | 1 | 0 | 2 |
| refactor (T-large) | 1 | 0–1 | 1 | 0 | 2–3 |
| experiment (standalone) | 1 | 1 | 0 | 1 | 2–3 |
| architecture | 1 | 1 | 0 | 0 | 2 |
| algorithm | 1 | 1 | 0 | 1 | 3 |
| mvp | 1 (grill ≤6 rounds) | 2 (scope + architecture) | 0 (folded) | 1 (with merge) | 4 |

Feature framing is tiered: T-small 1–3, T-medium 1–5, T-large 1–10 rounds. One
framing round is one touch; the caps are ceilings, not targets, and over-budget
triggers a retrospective.

Child experiments are covered by the parent's gates: an Algorithm child within
the approved protocol envelope, a Feature spike within the parent framing, and a
Bug diagnostic child add 0 human touches. A child that changes the parent's
metric, direction, threshold, stopping rule, budget, or scope adds 1 protocol
touch. An Experiment's merge is folded into the verdict/writeback. Refactor
merge and acceptance share one ticket.

5. **Links**: add `blocked_by` or `informed_by` only. Reject cycles and
   self-links. A hard dependency on an unaccepted architecture/algorithm item
   blocks execution. An Experiment child follows its parent: an Algorithm child
   sets `--parent K<algorithm>`, records `blocked_by` the parent's protocol
   approval, and writes `protocol_source: K<algorithm>` in its Spec; a Bug
   diagnostic child sets `--parent K<bug>` and `blocked_by` the Bug (cap
   T-medium); a Feature spike sets `--parent K<feature>` and `blocked_by` the
   spike decision. A Bug child follows the handoff table in
   `../osp-bug/SKILL.md`: a Feature child uses `--parent K<bug>` and
   `blocked_by` the scope-change framing decision.
6. **Capabilities**: read `.osp/capabilities.md`. It lists each agent's
   installed skills, plugins, and MCP servers by name and description; there is
   no fixed domain table. The full inventory is a large JSON: do not read it
   whole. Query it with
   `python scripts/osp_capabilities.py --find <text> [--agent <id>] [--kind
   skills|plugins|mcps]`. Match the task by name and description, preferring an
   MCP, then a functionally non-overlapping plugin or skill, then the OSP
   fallback. For each match, record `capability`, `tool`, `fallback`, and
   `required|optional` in `.osp/plan.md`. A missing required capability is
   `BLOCKED: missing <capability>`; a missing optional capability records `none`
   and uses the OSP fallback. Serena is optional (fallback: file reads + grep);
   when the MCP is present, load `skills/serena/SKILL.md` and query symbols
   before reading whole files.
7. **Create the work item**:
   `python scripts/osp_board.py add "<task>" --spec <primary_doc> --type <type>
   [--parent K<n>]` then `python scripts/osp_board.py move K<n> doing`.
   An Experiment uses its parent `K<n>` when it has one and `protocol_source`
   when the parent protocol covers it. Record `client_interaction:
   relay|direct` in `.osp/plan.md` (default `direct`; a channel per role such as
   an Orca bot Home → `direct`, one Q&A surface → `relay`), and update
   `.osp/state.md`. A delivery item is then handed to the PM; a decision item
   stays with the decision lead.
8. **Route the framing conversation** to the specialist in the table. For a
   delivery item that is the PM worker lead (the PM runs the whole chain); for
   a decision item it is the decision lead. The client confirms at the framing
   gate; the route lead never skips it.
9. **Record** the triage in the route lead's worklog:
   `.osp/roles/am/worklog.jsonl` for a `direct` delivery router,
   `.osp/roles/pm/worklog.jsonl` for `relay`, and the decision lead's worklog
   for architecture/algorithm, with the item, type, mode (Experiment), severity
   (Bug), size, budget, links, and next owner.

## Workflow routing

After the type is recorded, load the matching workflow:

| Type | Workflow | Trigger |
|---|---|---|
| feature | `osp-feature` | New or changed product behavior |
| bug | `osp-bug` | Existing behavior is wrong and a recorded failure signature exists |
| refactor | `osp-refactor` | Behavior-preserving structural change with a named target |
| experiment | `osp-experiment` | Diagnostic reproduction or pre-registered validation; a child of Bug / Feature / Algorithm or standalone |
| architecture | `osp-architecture` | Standalone structural decision; no product feature |
| algorithm | `osp-algorithm` | Formalized algorithm design, metric, baseline, child experiments |
| mvp | `osp-mvp` | A first product from an empty repository: no runnable product code and no accepted product SAD |

Condition rules:

- A non-deterministic Bug creates a diagnostic Experiment child (`--parent
  K<bug>`, `blocked_by` the Bug) capped at T-medium; the Bug parent stays
  blocked until the finding returns; a T-large diagnosis re-grades the Bug to
  its architecture lane.
- A Feature spike creates a validation Experiment child; the Feature does not
  switch type.
- An Algorithm validation creates a validation Experiment child; the child
  records `protocol_source: K<algorithm>`; if it stays within the parent's
  approved protocol envelope, it adds no human protocol touch.
- A Bug whose fix changes behavior beyond the defect creates a Feature child
  (`--parent K<bug>`, `blocked_by` the scope-change framing decision); the Bug
  type does not change.
- A Bug with no recorded failure signature is not a Bug; return to problem
  definition.
- A behavior change is not a refactor; re-triage it as a Feature. A public
  API/schema/data/dependency change is Architecture plus delivery, not a pure
  refactor.
- A refactor is always a standalone item; Feature/Bug may link it through
  `blocked_by` or `informed_by`, but never absorb a drive-by refactor.
- A T-large Feature stays `osp-feature`; a T-large Bug stays `osp-bug`. Their
  architecture lanes are internal.
- A standalone architecture decision with no product feature is
  `osp-architecture`, not `osp-feature`.
- An `mvp` request requires all three entry checks: `.osp/` exists, no
  runnable product code (a prototype branch does not count), and no accepted
  product SAD under `docs/sad/`. A failing check refuses `mvp` and names the
  correct route: existing code is a Feature, an existing SAD is a Feature or
  Bug, and a decision with no product is Architecture.
- An MVP never re-grades below T-large; a request that small is a Feature.

## Rules

- P0 (red mainline, data-loss risk, gate offline, security) may open `doing`
  immediately; framing is deferred but must be recorded before close.
- A request that creates new product scope is not triaged into delivery; it needs
  a product decision ticket first.
- T-small compresses ceremony, not gates: framing may be batched, merge and
  accept may share one checkpoint.
- The route lead does not answer the specialist's domain question during
  triage; a delivery router hands the item to the PM without framing it.

## Checklist

- [ ] `Project dir:` is recorded in `.osp/plan.md` before the work item exists.
- [ ] Type, family, size, decision class, and attention budget are recorded;
      a Bug also records severity.
- [ ] Links are acyclic and use only `blocked_by` / `informed_by`.
- [ ] Required capabilities are present or the item is blocked.
- [ ] The framing specialist is named and the client has a framing gate.
- [ ] The board row, plan, state, and worklog agree on the item id.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| dispatch | `references/osp-dispatch.md` | `osp-dispatch` |
