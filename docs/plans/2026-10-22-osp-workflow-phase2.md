# Plan: OSP workflow (Phase 2 components)

- Date: 2026-10-22
- Status: active
- Related: Spec docs/specs/2026-10-22-osp-workflow-phase2.md · ADR docs/adr/2026-10-22-docs-first-evolution-repath.md

## Goal

Deliver the Phase 2 single-agent serial workflow entry point (`/osp-workflow`) plus the `.osp/plan.md` session-checklist format — activating the dormant Stop evidence gate — without touching the hooks.

## Scope

- In: osp-workflow command (requirement line + bug line + plan.md bootstrap + write-back close-out); plan.md format documented in docs/README.md; README/SKILL integration; dogfood close-out (this plan/spec are themselves the dogfood).
- Out: roles directory, handoff files, new hooks (evidence gate stays unchanged), any multi-agent machinery (Phase 5).

## Steps

1. Create dogfood Plan + Spec via the doc mechanism — evidence: this file + the Spec exist with checked-in paths.
2. Implement `commands/osp-workflow.md` — evidence: file exists, canonical + .trae copies identical.
3. Document the plan.md format (Task/Stage/criteria mirror/write-back) in docs/README.md — evidence: Stop hook's "- [ ]" scan works unchanged against the documented shape.
4. Integrate (README usage block, SKILL planning bullet) and run regression — evidence: evals 10/10.

## Completion criteria

- [ ] /osp-workflow exists in canonical + deployed copies with all four sections (requirement line, bug line, plan.md bootstrap, write-back close-out)
- [ ] plan.md format documented in docs/README.md and mirrored into `.osp/plan.md` for this task
- [ ] README usage block and SKILL planning mention the workflow entry
- [ ] evals regression 10/10 (hooks untouched)
- [ ] All artifacts committed; working tree clean apart from the user's local contract.json preference

## Risks

- Hooks not yet enabled in Trae settings → the workflow ships but the machine gates stay dormant until the user enables them (enable steps handed to the user with this delivery).

## Refs

- Spec: docs/specs/2026-10-22-osp-workflow-phase2.md
- ADR: docs/adr/2026-10-22-docs-first-evolution-repath.md
