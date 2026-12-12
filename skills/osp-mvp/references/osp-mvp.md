# OSP MVP

## Overview

MVP is the delivery workflow for a first product. It is the sixth type
workflow; the shared contracts live in `../osp-workflow/protocol.md`, and
`osp-triage` owns the type/size/router record.

The workflow owns one route:

- `routes/mvp-greenfield.md` — the sixteen-stage greenfield design and delivery
  path. The size is always T-large; there is no MVP size rubric.

## Entry

Run `/osp-triage` to record type `mvp`, family `delivery`, size T-large, the
four-touch budget, links, and capabilities, and to create `K<n>`. Triage must
also pass the three entry checks before the item is created.

## Entry boundary

The route is allowed only when all three checks pass:

1. `.osp/` exists (run `/osp-init` first).
2. The repository has no runnable product code; a `prototype/<K>-<slug>` branch
   does not count as product code.
3. No accepted product SAD exists under `docs/sad/`.

| Situation | Type |
|---|---|
| No runnable product code and no accepted product SAD | `mvp` |
| Runnable product code exists | `feature` |
| An accepted product SAD exists | `feature` or `bug` |
| No code, only a structural decision | `architecture` |
| A hypothesis or measurement | `experiment` |

A failing check refuses `mvp` and names the correct route.

## Size and gates

- Always T-large. The Feature five-signal rubric already grades a new product as
  T-large; no MVP rubric is added.
- Four client touches: G1 framing, G2 MVP scope and success metric, G3
  architecture one-way doors plus the SAD `0.1.0` summary, G4 integrated
  acceptance and merge.
- The full stage table, artifacts, and gates live in
  `routes/mvp-greenfield.md`.

## Artifacts

- Living PRD `docs/prd/index.md` plus the current phase document.
- Living SAD `docs/sad/` at `0.1.0`.
- change TRD `docs/trd/<date>-<slug>/`.
- ADR(s) with the plain-language summary.
- Parent and child Specs under `docs/specs/`.
- `docs/CONTEXT.md` and a root `VERSION` file at `0.1.0`.

## Shared gates

- `../osp-workflow/protocol.md` — commit requests, worklog timing, review
  matrix, merge/accept, stage handoff.
- `../osp-triage/triage.md` — the entry checklist; no MVP size rubric.
- The route file's stage table defines the order; the shared protocol defines
  the gates.

## Boundaries

- No brownfield SAD bootstrap; that is a separate future work item.
- No deployment, hosting, monitoring, or production launch inside the MVP.
- No new document type, size rubric, server, database, console, or terminal
  CLI.
- No execution; the route dispatches to the specialist roles.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## References

- Route: `routes/mvp-greenfield.md`
- Shared gates: `../osp-workflow/protocol.md`
- Entry checklist: `../osp-triage/triage.md`
- Document system: `../osp-workflow/doc-system.md`
- Architecture design method: `../osp-architecture-design/SKILL.md`
- Architecture scan method: `../osp-architecture-scan/SKILL.md`
