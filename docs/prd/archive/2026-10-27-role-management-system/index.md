# PRD: OSP role management system

- Date: 2026-10-27
- Status: review; runtime retired 2026-12-01

> The server, SQLite index, `roleloader`, console, and runtime installer are
> historical. Current OSP keeps role packages, JSONL work logs, hook/Git gates,
> documents, and the board. See ADR
> [2026-12-01-remove-runtime-cli](../../adr/2026-12-01-remove-runtime-cli.md).

## Sections

- [business.md](business.md) — problem, goals, business flow, success metrics
- [features.md](features.md) — feature list, per-feature flow and description
- [user-flows.md](user-flows.md) — personas, scenarios, operation flows, prototype notes
- [roadmap.md](roadmap.md) — priority matrix, milestones M1-M3
- [structure.md](structure.md) — product structure, information architecture

## Summary

OSP promotes its four stage cards into a file-based role system: canonical role packages in `roles/`, append-only `worklog.jsonl` ledgers, hook-based commit/evidence gates, and a Markdown board. Execution belongs to the host; module analysis lives in the standalone TopoCodology project.

## Reading guide (load only what your role needs)

- Requirement analyst → business.md + features.md
- UX / flows → user-flows.md
- Engineer → features.md (flows) + the active Spec + TRD conventions.md
- Reviewer → roadmap.md (milestones) + the active Spec
