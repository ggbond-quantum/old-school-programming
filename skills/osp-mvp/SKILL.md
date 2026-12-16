---
name: osp-mvp
description: '[Requirements & product] Run an MVP work item from an empty repository: PRD, SAD, and a demonstrable first product. Not for changes to an existing product.'
---

# OSP MVP

MVP is one of the four type workflows: the delivery workflow for a first product from an empty repository.

## Trigger

- Run an MVP work item from an empty repository: PRD, SAD, and a demonstrable first product
- Not for changes to an existing product.

## Procedure

1. Entry and **Entry boundary**: run `/osp-triage` to record type `mvp`, family `delivery`, size T-large, the four-touch budget, links, and capabilities, and to create `K<n>`. The route is allowed only when `.osp/` exists (run `/osp-init` first), there is no runnable product code, and no accepted product SAD exists; the full checklist, prototype-branch handling, and refusal routing live in `../osp-triage/triage.md` ("MVP entry checklist").
2. Size and gates: Always T-large; the Feature five-signal rubric already grades a new product as T-large, and no MVP size rubric is added. Four client touches: G1 framing, G2 MVP scope, G3 architecture decision, G4 acceptance + merge; the gate artifacts, commit timing, and budget live in `routes/mvp-greenfield.md` ("Client gates and budget").
3. Stage order: intake -> problem definition -> MVP scope -> greenfield recon -> design -> design review -> architecture decision -> decomposition -> child delivery -> propagation -> integrated acceptance -> writeback and close; the twelve-stage table in `routes/mvp-greenfield.md` owns owners, artifacts, gates, worker order, and the requirement-commit/post-review-batch flow.
4. Documents and versioning: Living PRD and phase PRD, Living SAD at `0.1.0`, change TRD, ADRs, Algorithm Note (conditional), Parent and child Specs, glossary, and a root `VERSION` file; paths, sole-writer rules, and the parent-Spec scope contract live in `routes/mvp-greenfield.md` ("Documents and versioning") and `../osp-workflow/doc-system.md`.
5. Decomposition and foundation: `osp-tickets` owns slice validity; the foundation-plus-slices caps, child sizes, foundation acceptance, and the single `mvp/K<n>-<slug>` parent branch live in `routes/mvp-greenfield.md` ("Decomposition and foundation").
6. Done definition: the parent closes only when the route's done checklist passes (`routes/mvp-greenfield.md`, "Done definition"): walking skeleton, clean-environment quickstart, SAD/PRD agreement, no open Blocker/High, and the client's personal demo acceptance.
7. Lane skills: `osp-codebase-design` blank-slate mode, `osp-architecture-design` bootstrap mode, and `osp-integrated-acceptance` mvp mode; `algo-designer` is dispatched only when the MVP has algorithm content. `osp-problem-definition`, the `osp-codebase-design` domain-modeling recipe (`../osp-codebase-design/references/domain-modeling.md`), `osp-prd`, `osp-doc-review`, `osp-build`, `osp-propagate`, and the `osp-pr` merge recipe (`../osp-pr/references/merge.md`) are reused unchanged.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/mvp-greenfield.md` | The twelve-stage route, stage table, client gates and budget, decomposition, done definition, and route checklist |
| `../osp-problem-definition/SKILL.md` | Problem definition at stage 2 |
| `../osp-architecture-design/SKILL.md` | Architecture bootstrap mode and greenfield recon design |
| `../osp-tickets/SKILL.md` | Decomposition slice validity at stage 8 |
| `../osp-integrated-acceptance/SKILL.md` | Integrated acceptance MVP mode at stage 11 |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Entry boundary: Procedure step 1 and `../osp-triage/triage.md` ("MVP entry checklist"); no MVP size rubric.
- Client gates: G1–G4 and the four-touch budget in `routes/mvp-greenfield.md` ("Client gates and budget").
- Supporting gates: commit and worklog timing `../osp-workflow/delivery-git.md`; review matrix `../osp-workflow/review.md`; stage handoff `../osp-workflow/dispatch.md`; document contract `../osp-workflow/doc-system.md`.

## Stop

- A failing entry check refuses `mvp`; triage names the correct route (`../osp-triage/triage.md`). `.osp/` missing: run `/osp-init` first.
- Route stop conditions (deployment requests, oversized children, missing subagent capability, SAD version source, client silence, SAD/code disagreement, quickstart failure): `routes/mvp-greenfield.md` ("Stop rules").
- No brownfield SAD bootstrap; that is a separate future work item.
- No deployment, hosting, monitoring, or production launch inside the MVP.
- No new document type, size rubric, server, database, console, or terminal CLI.
- No direct execution by the MVP skill; the route hands each stage to its specialist role.
- Never self-accept.
