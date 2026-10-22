# ADR: Docs-first evolution repath

- Date: 2026-10-22
- Status: accepted

## Context

The feasibility study's original evolution path ordered the phases as: Phase 1 Bootstrap contract + experience library, Phase 2 lightweight kanban, Phase 3 controlled multi-agent. Two later design artifacts exposed a dependency the original order violated:

1. The multi-agent workflow design (docs/intent/multi-agent-workflow.md, local) has its roles consume Plan/PRD/TRD/Spec/ADR documents on demand — the workflow has nothing to read until the doc mechanisms exist.
2. The distilled-contract pattern's own applicability conditions (a process worth freezing + deterministic verification signals, per BootstrapAgent in the feasibility study) argue that Bootstrap must come *after* the process it freezes has stabilized.

## Decision

Reorder the evolution path to: Phase 1 document infrastructure (Plan/PRD/TRD/Spec/ADR + `templates/` + `<yyyy-mm-dd>-<title>` naming + size tiers) → Phase 2 user-to-development workflow (single agent, serial) → Phase 3 Bootstrap mechanism (outputs under `.osp/bootstrap/`) → Phase 4 kanban → Phase 5 controlled multi-agent → Phase 6 self-evolution.

## Alternatives considered

- Keep Bootstrap first (original path) — rejected: the contract would freeze a process that is still changing; its own applicability conditions fail at that point.
- One big-bang phase combining docs + workflow + Bootstrap — rejected: violates the small-composable philosophy (risk R11) and makes eval attribution impossible.
- Docs first, but workflow as multi-role parallel from day one — deferred to Phase 5 per the Nazgul default (single agent, dispatch only when needed); 15×-token cost evidence supports the serial default.

## Consequences

- Positive: each phase consumes the previous phase's outputs (docs feed the workflow; the workflow stabilizes what Bootstrap freezes); document roles get a concrete substrate; the evidence gate stays unchanged (durable criteria in Spec, session mirror in `.osp/plan.md`).
- Negative / costs: the lightweight experience library waits until Phase 6; durable docs add up-front structure — mitigated by size tiers (T-small tasks skip docs entirely).
- Follow-ups: `/osp-doc` scaffolding command shipped with this ADR; TRD conventions become the review baseline for future code; Bootstrap output location fixed at `.osp/bootstrap/` (commit policy for it decided at Phase 3).
