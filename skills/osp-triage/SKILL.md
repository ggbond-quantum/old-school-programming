---
name: osp-triage
description: '[Process & team] Triage a request into a work item, then dispatch an approved brief to the PM or a specialist.'
---

# OSP Triage

Triage a request into a work item, then dispatch an approved brief to the PM or a specialist.

## Trigger

- Triage a request into a work item, then dispatch an approved brief to the PM or a specialist.
- A request needs a type, family, size, decision class, attention budget, links, and capabilities before any specialist starts.
- A new request enters the router (`am`, the route lead); dispatch execution mechanics live in `../osp-workflow/dispatch.md`.

## Procedure

The route lead runs triage before any specialist starts. It answers one question: **what kind of work item is this, who owns the next stage, and what does the client have to decide?** The route lead is the router (`am`). Inputs: the request verbatim; `.osp/kanban.md`, `.osp/inbox.jsonl`, `.osp/state.md`; `.osp/capabilities.md`; existing primary documents and links.

0. **Project directory** — read `Project dir:` from `.osp/plan.md`. If it is missing, ask the client and stop; do not create `K<n>` until the absolute path is recorded. Record it in the triage worklog line.
1. **Classify the type** (one of four):

| Type | Family | Default primary doc | Framing specialist |
|---|---|---|---|
| feature | delivery | Spec | pm |
| bug | delivery | Spec (T-small: `.osp/plan.md`) | pm |
| experiment | evidence | Spec | pm (worker lead) |
| mvp | delivery | Parent Spec (+ PRD / SAD / TRD / ADR) | pm |

A work item is created by the router and led by the PM worker lead.

2. **Set the size**: T-small / T-medium / T-large, per `docs/README.md`. Feature, Bug, and Experiment use their five-signal rubrics in `triage.md`; an MVP is always T-large and has no size rubric. A Bug also records severity P0/P1/P2; an Experiment also records mode `diagnostic` or `validation`.
3. **Set the decision class**: one-way = schema/migration, deletion, public API, new dependency, security, scope change, or a T-large target that removes a widely used seam or crosses a module boundary; two-way = implementation choices, local reversible refactors, test structure.
4. **Set the attention budget** (human touches):

| Type | Framing | Decision | Merge | Acceptance | Total |
|---|---|---|---|---|---|
| feature | 1–3 / 1–5 / 1–10 (by tier) | 0–2 | 1 | 1 | T-small 3–5; T-medium 3–9; T-large 3–14 |
| bug (T-small / T-medium) | 1 (batchable) | 0 | 1 (batchable) | 1 (T-small batch) | 2–3 |
| bug (T-large) | 1 | 1 | 1 | 1 | 3–4 |
| experiment (standalone) | 1 | 1 | 0 | 1 | 2–3 |
| mvp | 1 (grill ≤10 rounds) | 2 (scope + architecture) | 0 (folded) | 1 (with merge) | 4 |

Feature framing is tiered: T-small 1–3, T-medium 1–5, T-large 1–10 rounds. One framing round is one touch; the caps are ceilings, not targets, and over-budget triggers a retrospective. Child experiments add 0 human touches unless they change the parent's metric, direction, threshold, stopping rule, budget, or scope (+1). An Experiment's merge is folded into the verdict/writeback.

5. **Links**: add `blocked_by` or `informed_by` only. Reject cycles and self-links. Child rules are owned by `../osp-bug/SKILL.md` and `../osp-experiment/SKILL.md`: a Bug diagnostic child is capped at T-medium; a Feature spike links the spike decision; a Bug scope change links the scope-change framing decision.
6. **Capabilities**: read `.osp/capabilities.md`; it lists each agent's installed skills, plugins, and MCP servers by name and description, with no fixed domain table. Do not read the full inventory JSON; query it with `python scripts/osp_capabilities.py --find <text> [--agent <id>] [--kind skills|plugins|mcps]`. Match by name and description, preferring an MCP, then a functionally non-overlapping plugin or skill, then the OSP fallback. Record `capability`, `tool`, `fallback`, and `required|optional` in `.osp/plan.md`. A missing required capability is `BLOCKED: missing <capability>`; a missing optional capability records `none` and uses the fallback. Serena is optional (fallback: file reads + grep); when present, load `skills/serena/SKILL.md` and query symbols before reading whole files.
7. **Create the work item**: `python scripts/osp_board.py add "<task>" --spec <primary_doc> --type <type> [--parent K<n>]` then `python scripts/osp_board.py move K<n> doing`. An Experiment uses its parent `K<n>` when it has one and `protocol_source` when the parent protocol covers it. Update `.osp/state.md`; the delivery item is then handed to the PM.
8. **Route the framing conversation** to the PM worker lead. The PM runs the whole chain; the client confirms at the framing gate, and the route lead never skips it.
9. **Record** the triage in `.osp/roles/am/worklog.jsonl`: item, type, mode (Experiment), severity (Bug), size, budget, links, and next owner.

**Workflow routing:**

| Type | Workflow | Trigger |
|---|---|---|
| feature | `osp-feature` | New or changed product behavior |
| bug | `osp-bug` | Existing behavior is wrong and a recorded failure signature exists |
| experiment | `osp-experiment` | Diagnostic reproduction or pre-registered validation; a child of Bug / Feature or standalone |
| mvp | `osp-mvp` | A first product from an empty repository: no runnable product code and no accepted product SAD |

- A non-deterministic Bug creates a diagnostic Experiment child capped at T-medium; a T-large diagnosis re-grades the Bug to its refactor lane. A Bug with no recorded failure signature returns to problem definition.
- A Feature spike creates a validation Experiment child; the Feature does not switch type. A Bug scope change creates a Feature child; the Bug type does not change.
- A standalone refactor request is not a work type; ask what Feature behavior or Bug defect it serves and re-triage there, or decline. A public API/schema/data/dependency change is a Feature or Bug whose delivery includes the architecture design stage.
- A T-large Feature stays `osp-feature`; a T-large Bug stays `osp-bug`. Their refactor lanes are internal.
- An `mvp` request requires `.osp/`, no runnable product code (a prototype branch does not count), and no accepted product SAD under `docs/sad/`; a failing check names the correct route and an MVP never re-grades below T-large.
- P0 (red mainline, data-loss risk, gate offline, security) may open `doing` immediately; framing is deferred but recorded before close.
- A request that creates new product scope is not triaged into delivery; it needs a product decision ticket first.
- T-small compresses ceremony, not gates: framing may be batched, merge and accept may share one checkpoint.
- The route lead does not answer the specialist's domain question during triage; a delivery router hands the item to the PM without framing it.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- `Project dir:` is recorded in `.osp/plan.md` before the work item exists.
- Type, family, size, decision class, budget, and (Bug) severity are recorded; links are acyclic.
- Required capabilities are present or the item is blocked.
- The framing specialist is named, the client has a framing gate, and the board row, plan, state, and worklog agree on the item id.

## Stop

- Stop when `Project dir:` is missing from `.osp/plan.md`: ask the client; do not create `K<n>`.
- No standalone refactor type or lane; a standalone refactor request is declined or re-triaged to the Feature or Bug it serves.
- The route lead never skips the framing gate and never answers the specialist's domain question during triage.
- Never self-accept.
