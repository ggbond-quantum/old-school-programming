---
name: osp-mvp
description: '[Requirements & product] Run an MVP work item from an empty repository: PRD, SAD, and a demonstrable first product. Not for changes to an existing product.'
---

# OSP MVP

MVP is one of the four type workflows: a first product from an empty repository.

## Trigger

- Run an MVP work item from an empty repository: PRD, SAD, and a demonstrable
  first product.
- Not for changes to an existing product.

## Procedure

1. Entry and **Entry boundary**: run `/osp-triage` (type `mvp`, T-large,
   four-touch budget) to create `K<n>`. Allowed only when `.osp/` exists
   (`/osp-init` first), there is no runnable product code, and no accepted
   product SAD exists; the full checklist and refusal routing live in
   `../osp-triage/triage.md` ("MVP entry checklist").
2. Size and gates: Always T-large (the Feature five-signal rubric already
   grades a new product T-large; no MVP size rubric). Four client touches: G1
   framing, G2 MVP scope, G3 architecture decision, G4 acceptance + merge;
   artifacts and budget in `routes/mvp-greenfield.md`.
3. Stage order: the twelve-stage table in `routes/mvp-greenfield.md` owns
   stages, owners, artifacts, gates, worker order, and commit flow.
4. Documents and versioning: Living PRD and phase PRD, Living SAD at `0.1.0`,
   change TRD, ADRs, Algorithm Note (conditional), Parent and child Specs,
   glossary, and a root `VERSION` file; paths and sole-writer rules in
   `routes/mvp-greenfield.md`.
5. Decomposition and foundation: `osp-tickets` owns slice validity; the caps,
   child sizes, foundation acceptance, and the single `mvp/K<n>-<slug>` parent
   branch in `routes/mvp-greenfield.md`.
6. Done definition: the parent closes only when the route's done checklist
   passes (walking skeleton, clean-environment quickstart, SAD/PRD agreement,
   no open Blocker/High, client demo acceptance).
7. Lane skills: `osp-codebase-design` blank-slate mode,
   `osp-architecture-design` cold-start mode, `osp-integrated-acceptance` mvp
   mode; `algo-designer` only for algorithm content. Other OSP skills are
   reused unchanged.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/mvp-greenfield.md` | Twelve-stage route, client gates, decomposition, done definition |
| `../osp-problem-definition/SKILL.md` | Problem definition at stage 2 |
| `../osp-architecture-design/SKILL.md` | Architecture cold-start mode |
| `../osp-tickets/SKILL.md` | Decomposition slice validity at stage 8 |
| `../osp-integrated-acceptance/SKILL.md` | Integrated acceptance MVP mode at stage 11 |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Entry boundary: Procedure step 1 and `../osp-triage/triage.md`; no MVP size
  rubric. Client gates G1–G4 and the four-touch budget:
  `routes/mvp-greenfield.md`.
- Supporting gates: `../osp-workflow/delivery-git.md`, `review.md`,
  `doc-system.md`; dispatch: `../osp-dispatch/SKILL.md`.

## Stop

- A failing entry check refuses `mvp`; triage names the correct route.
  `.osp/` missing: run `/osp-init` first.
- Route stop conditions: `routes/mvp-greenfield.md`.
- No deployment, hosting, monitoring, or production launch inside the MVP.
- No new document type, size rubric, server, database, console, or terminal
  CLI. The route hands each stage to its specialist role.
- Never self-accept.