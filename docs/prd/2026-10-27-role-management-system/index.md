# PRD: OSP role management system

- Date: 2026-10-27
- Status: review

## Sections

- [business.md](business.md) — problem, goals, business flow, success metrics
- [features.md](features.md) — feature list, per-feature flow and description
- [user-flows.md](user-flows.md) — personas, scenarios, operation flows, prototype notes
- [roadmap.md](roadmap.md) — priority matrix, milestones M1-M3
- [structure.md](structure.md) — product structure, information architecture

## Summary

OSP promotes its four stage cards into a complete role system: canonical role packages in `roles/`, a local role server (Python/FastAPI + SQLite, default port 6666), a TypeScript console, a `roleloader` command, and a workflow that dispatches one sub-agent per selected role. Work logs, commit requests, and the project's module graph become queryable data instead of scattered files.

## Reading guide (load only what your role needs)

- Requirement analyst → business.md + features.md
- UX / flows → user-flows.md
- Engineer → features.md (flows) + the active Spec + TRD conventions.md
- Reviewer → roadmap.md (milestones) + the active Spec
