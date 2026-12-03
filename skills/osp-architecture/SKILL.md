---
name: osp-architecture
description: 'Run an Architecture work item: a standalone structural decision that produces ADRs, TRD invariants, and a component-boundary map, with no product feature. Use when the client asks for an architecture decision, a migration shape, or a system boundary. Not for a Feature that needs architecture work (use osp-feature, whose T-large lane owns it), module interface design (osp-codebase-design), or code changes.'
---

# OSP Architecture

## Overview

Architecture is a decision work item. It produces binding architecture
decisions — ADRs, TRD invariants, and a component-boundary map — not a product
feature and not code. A T-large Feature keeps its own architecture lane; this
workflow is for a standalone architecture decision.

This is **basic content**. The detailed stage table and role handoffs are owned
by a separate Architecture design session; this skill makes the workflow
triggerable and records the contract.

## First step

Run `/osp-triage` to record type `architecture`, family `decision`, size,
decision class, attention budget, links, and capabilities, and to create
`K<n>`.

## High-level stages

| # | Stage | Owner | Output |
|---|---|---|---|
| 1 | Intake | AM / architect | `K<n>`, scope, decision question |
| 2 | Full-repo scan | architect | `.osp/context/architecture-scan.md` + receipt |
| 3 | Domain model | architect | `docs/CONTEXT.md` + glossary delta |
| 4 | Codebase design | architect | TRD module/seam map + conventions delta |
| 5 | Architecture design | architect | TRD spine + NFR sweep + component map + ADR(s) |
| 6 | Review | reviewer | ADR/TRD consistency verdict |
| 7 | Decision | client | One-way-door ticket; ADR accepted |

UX is inserted only when the decision is user-visible. The design procedures
are `osp-domain-modeling`, `osp-codebase-design`, and
`osp-architecture-design`; this workflow owns the decision item and its gates.

## Primary documents

- `docs/adr/<yyyy-mm-dd>-<slug>.md`
- `docs/trd/<yyyy-mm-dd>-<slug>/architecture.md` / `conventions.md`
- `docs/CONTEXT.md` when the decision changes the domain vocabulary.
- No product PRD.

## Shared gates

- `../osp-workflow/protocol.md` — commit requests, worklog, review, merge,
  accept, stage handoff.
- The client owns the one-way-door decision and the ADR acceptance.

## Boundaries

- No product feature; use `osp-feature`.
- No module interface design; use `osp-codebase-design`.
- No UX flows; use `osp-ux` when user-visible.
- No code changes.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
