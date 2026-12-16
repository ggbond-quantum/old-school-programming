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

1. Entry and **Entry boundary**: run `/osp-triage` to record type `mvp`, family `delivery`, size T-large, the four-touch budget, links, and capabilities, and to create `K<n>`. The route is allowed only when all three checks pass: `.osp/` exists (run `/osp-init` first); there is no runnable product code (a `prototype/<K>-<slug>` branch does not count as product code); and no accepted product SAD exists under `docs/sad/`. A failing check refuses `mvp` and names the correct route.

| Situation | Type |
|---|---|
| No runnable product code and no accepted product SAD | `mvp` |
| Runnable product code exists | `feature` |
| An accepted product SAD exists | `feature` or `bug` |
| No code, only an architecture or algorithm review request | teaching review, not a work type |
| A hypothesis or measurement | `experiment` |

2. Size and gates: Always T-large; the Feature five-signal rubric already grades a new product as T-large, and no MVP size rubric is added. Four client touches: G1 framing, G2 MVP scope and success metric, G3 architecture one-way doors plus the SAD `0.1.0` summary, G4 integrated acceptance and merge. The workflow owns one route, `routes/mvp-greenfield.md`, the twelve-stage greenfield design and delivery path; its stage table defines the stages, owners, artifacts, gates, and human touches.
3. Stage order: intake -> problem definition (G1) -> MVP scope (G2) -> greenfield recon -> design (UX contract conditional, domain model, initial codebase design, architecture bootstrap, algorithm design conditional) -> design review -> architecture decision (G3) -> decomposition -> child delivery -> propagation + post-propagation review -> integrated acceptance (G4) -> writeback and close. Worker order is `PM -> architect or algo-designer -> engineer -> reviewer -> PM`; the PM chooses `architect` or `algo-designer` by content, and an MVP with no algorithm content records the waiver. The parent Spec/PRD at stage 2 is the requirement commit; architecture documents stay uncommitted in the item worktree and join the delivery post-review batch after the final code review, before merge, and the G3 decision reads the ADR from the worktree.
4. Documents and versioning: Living PRD `docs/prd/index.md` + current phase document; Living SAD `docs/sad/` at `0.1.0`; change TRD `docs/trd/<date>-<slug>/`; ADRs `docs/adr/<date>-<slug>.md`; Algorithm Note `docs/algorithms/<date>-<slug>.md` when algorithm content exists; Parent and child Specs `docs/specs/`; glossary `docs/CONTEXT.md`; a root `VERSION` file at `0.1.0` created by the foundation child. The PM is the sole living-PRD writer in bootstrap, the architect is the sole SAD/change-TRD writer, and each role writes its own Spec. The parent Spec is the primary document: MVP scope checklist, acceptance themes, child index, integration criteria.
5. Decomposition and foundation: `osp-tickets` owns slice validity at stage 8 and the route's caps stay with the route: exactly one foundation child created first, two to five vertical-slice children after it, six children in total at most. Every child is a Feature and T-small or T-medium; a child that grows to T-large means the decomposition failed and must be split again. Children carry `parent: K<n>`, the parent Spec holds the child index and integration criteria, and one parent branch (`mvp/K<n>-<slug>`) merges once.
6. Done definition: the parent row moves to `done` only when the walking skeleton runs; every in-scope capability is demonstrable through a real entry point (CLI, HTTP, UI, or a library's public API), not only a test path; all tests pass in a clean environment following the README quickstart in one attempt; the SAD and PRD agree with the implementation and `osp_sad_check.py` and the docs index check pass; no Blocker or High is open; the client personally runs the demo and accepts the MVP; and all children are `done`, the parent Spec's integration criteria are checked, and the parent branch is merged once.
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
- Entry boundary: `.osp/` exists, no runnable product code, no accepted product SAD under `docs/sad/`; a failing check refuses `mvp`.
- Client gates: G1 framing, G2 MVP scope and success metric, G3 architecture one-way doors plus the SAD `0.1.0` summary, G4 integrated acceptance and merge; attention budget framing 1, decision 2, merge 0 (folded into G4), acceptance 1, total 4; grill rounds are dialogue inside the G1 ticket.
- Supporting gates: commit and worklog timing `../osp-workflow/delivery-git.md`; review matrix `../osp-workflow/review.md`; stage handoff `../osp-workflow/dispatch.md`; document contract `../osp-workflow/doc-system.md`.
- Entry checklist: `../osp-triage/triage.md`; no MVP size rubric.

## Stop

- Product code already exists: refuse `mvp` and triage as Feature. An accepted product SAD exists: refuse `mvp` and triage as Feature or Bug.
- `.osp/` is missing: run `/osp-init` first.
- The client wants deployment or hosting inside the MVP: keep it out; create a Feature after acceptance.
- A child grows to T-large: decomposition failed; split it again.
- No subagent for the greenfield recon: report the blocker and stop; there is no solo fallback.
- The SAD version cannot be read: block and resolve the project version source before G3.
- The client is silent at G2, G3, or G4: block; never auto-approve.
- The SAD and the code disagree at acceptance: block; the architect corrects the SAD first.
- The README quickstart fails from a clean environment: MVP is not done; fix the foundation or affected child.
- No brownfield SAD bootstrap; that is a separate future work item.
- No deployment, hosting, monitoring, or production launch inside the MVP.
- No new document type, size rubric, server, database, console, or terminal CLI.
- No direct execution by the MVP skill; the route hands each stage to its specialist role.
- Never self-accept.
