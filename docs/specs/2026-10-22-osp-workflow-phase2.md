# Spec: OSP workflow (Phase 2 components)

- Date: 2026-10-22
- Status: active
- traces_to: feasibility study §演进路径 Phase 2 (local, docs/research/) · Plan docs/plans/2026-10-22-osp-workflow-phase2.md
- Tech refs: scripts/osp_hook.py Stop handler (unchanged — it scans `- [ ]` lines in .osp/plan.md)

## Background

Phase 1 delivered the doc mechanisms but two things are missing for the Phase 2 workflow to function: an orchestration entry point that walks a requirement or a bug through intent mining → docs → build → write-back, and a creation path for `.osp/plan.md` (the Stop evidence gate currently reads a file nothing creates — it is dormant).

## Acceptance criteria

- [ ] `commands/osp-workflow.md` exists (canonical) and is synced to `.trae/commands/` with four sections: requirement line (batched intent mining at the HITL pause + size-tier doc dispatch), bug line (red → fix → green), `.osp/plan.md` bootstrap (Task / Stage / criteria mirrored from the active Spec / write-back items), and write-back close-out
- [ ] The `.osp/plan.md` session-checklist format is documented in docs/README.md (evidence-gate contract section), uses `- [ ]` checkboxes, and is created for this task as the dogfood instance
- [ ] README usage block lists `/osp-workflow`; the SKILL planning section references it in one line (both canonical + .trae synced)
- [ ] evals regression passes 10/10 (hooks and evals untouched)
- [ ] Everything committed with a clean tree except the user's local `.osp/contract.json` preference

## Write-back check

- [ ] New architectural decision? No — this implements ADR 2026-10-22 (docs-first repath); the plan.md format follows the already-documented evidence-gate contract. No new ADR needed.
- [ ] Conventions or architecture changed? No code added; conventions untouched.
- [ ] Structure changed? Yes (new command + docs) → refresh the digest with `python scripts/osp_init.py`.
