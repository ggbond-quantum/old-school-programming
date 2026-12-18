---
name: osp-triage
description: '[Process & team] Triage a request into a work item, then dispatch an approved brief to the PM or a specialist.'
---

# OSP Triage

## Trigger

- A request needs type, family, size, decision class, attention budget, links,
  and capabilities before any specialist starts.
- New requests enter the router (`am`, the route lead); dispatch mechanics:
  `../osp-dispatch/SKILL.md`.

## Procedure

Inputs: the request verbatim; `.osp/kanban.md`, `.osp/inbox.jsonl`,
`.osp/state.md`; `.osp/capabilities.md`; existing primary documents and links.

0. **Project directory** — read `Project dir:` from `.osp/plan.md`; if missing,
   ask the client and stop. No `K<n>` until the absolute path is recorded in
   plan and the triage worklog line.
1. **Classify the type** (one of four):

| Type | Family | Default primary doc | Framing specialist |
|---|---|---|---|
| feature | delivery | Spec | pm |
| bug | delivery | Spec (T-small: `.osp/plan.md`) | pm |
| experiment | evidence | Spec | pm (worker lead) |
| mvp | delivery | Item Spec (+ PRD / SAD / TRD / ADR) | pm |

2. **Set the size**: T-small / T-medium / T-large per `docs/README.md`.
   Feature, Bug, and Experiment use the five-signal rubrics in `triage.md`;
   MVP follows the MVP entry checklist there. A Bug records severity P0/P1/P2;
   an Experiment records mode `diagnostic` or `validation`.
3. **Set the decision class**: one-way = schema/migration, deletion, public
   API, new dependency, security, scope change, or a T-large target removing a
   widely used seam or crossing a module boundary; two-way = implementation
   choices, local reversible refactors, test structure.
4. **Set the attention budget** (human touches):

| Type | Framing | Decision | Merge | Acceptance | Total |
|---|---|---|---|---|---|
| feature | 1–3 / 1–5 / 1–10 (by tier) | 0–2 | 1 | 1 | T-small 3–5; T-medium 3–9; T-large 3–14 |
| bug (T-small / T-medium) | 1 (batchable) | 0 | 1 (batchable) | 1 (T-small batch) | 2–3 |
| bug (T-large) | 1 | 1 | 1 | 1 | 3–4 |
| experiment (standalone) | 1 | 1 | 0 | 1 | 2–3 |
| mvp | 1 (grill ≤10 rounds) | 2 (scope + architecture) | 0 (folded) | 1 (with merge) | 4 |

One framing round is one touch; caps are ceilings, over-budget triggers a
retrospective. Child experiments add 0 touches unless they change the parent's
metric, direction, threshold, stopping rule, budget, or scope (+1). An
Experiment's merge folds into the verdict/writeback.

5. **Links**: `blocked_by` or `informed_by` only; reject cycles and self-links.
   Child rules: `../osp-bug/SKILL.md`, `../osp-experiment/SKILL.md` — a Bug
   diagnostic child caps at T-medium; a Feature spike links the spike decision;
   a Bug scope change links the scope-change framing decision.
6. **Capabilities**: `.osp/capabilities.md` lists each agent's skills, plugins,
   and MCP servers by name and description. Query with
   `python scripts/osp_capabilities.py --find <text> [--agent <id>] [--kind skills|plugins|mcps]`;
   never read the full inventory JSON. Prefer an MCP, then a non-overlapping
   plugin or skill, then the OSP fallback. Record `capability`, `tool`,
   `fallback`, and `required|optional` in `.osp/plan.md`. Missing required:
   `BLOCKED: missing <capability>`; missing optional: `none` plus the fallback.
   Serena is optional; when present, load `skills/serena/SKILL.md` and query
   symbols before whole files.
7. **Create the work item**:
   `python scripts/osp_board.py add "<task>" --spec <primary_doc> --type <type> [--parent K<n>]`
   then `python scripts/osp_board.py move K<n> doing`. An Experiment uses its
   parent `K<n>` and `protocol_source` when the parent protocol covers it.
   Update `.osp/state.md`; hand the delivery item to the PM.
8. **Route framing** to the PM worker lead, who runs the whole chain; the
   client confirms at the framing gate.
9. **Record** in `.osp/roles/am/worklog.jsonl`: item, type, mode (Experiment),
   severity (Bug), size, budget, links, next owner.

**Workflow routing:**

| Type | Workflow | Trigger |
|---|---|---|
| feature | `osp-feature` | New or changed product behavior |
| bug | `osp-bug` | Existing behavior is wrong and a recorded failure signature exists |
| experiment | `osp-experiment` | Diagnostic reproduction or pre-registered validation; a child of Bug / Feature or standalone |
| mvp | `osp-mvp` | A first product from an empty repository: no runnable product code and no accepted product SAD |

- A non-deterministic Bug creates a diagnostic Experiment child (cap: step 5);
  a T-large diagnosis re-grades the Bug to its refactor lane.
- A Feature spike creates a validation Experiment child; a Bug scope change
  creates a Feature child.
- A standalone refactor is not a work type: re-triage to the Feature or Bug it
  serves, or decline. Public API/schema/data/dependency changes are Features or
  Bugs whose delivery includes architecture design.
- T-large items stay in `osp-feature`/`osp-bug`; refactor lanes are internal.
- `mvp` must pass the MVP entry checklist in `triage.md`.
- P0 (red mainline, data-loss risk, gate offline, security) may open `doing`
  immediately; framing is deferred but recorded before close.
- New product scope needs a product decision ticket first, not delivery triage.
- T-small compresses ceremony, not gates: framing, merge, and acceptance may
  batch.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- `Project dir:` recorded in `.osp/plan.md` before the work item exists.
- Type, family, size, decision class, budget, and (Bug) severity recorded;
  links acyclic; required capabilities present or the item blocked.
- Framing specialist named; client framing gate exists; board, plan, state,
  and worklog agree on the item id.

## Stop

- `Project dir:` missing from `.osp/plan.md`: ask the client; do not create
  `K<n>`.
- No standalone refactor type or lane; decline or re-triage.
- The route lead never skips the framing gate, never answers the specialist's
  domain question during triage, and never self-accepts.