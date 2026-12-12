# Plan: Three-arm constraint pilot + Phase 3 Bootstrap contract

- Date: 2026-10-22
- Status: active
- Related: Spec docs/specs/2026-10-22-three-arm-and-bootstrap.md; ADR 2026-10-22-docs-first-evolution-repath; feasibility study R1 + Phase 3

## Goal

Close the R1 evidence gap with a three-arm pilot (baseline / instruction / plugin) and deliver the Phase 3 Bootstrap distilled-contract mechanism under `.osp/bootstrap/` — both approved in one user directive.

## Scope

- In: (A) pilot — three background sub-agents, identical beginner task (Chinese todo CLI), pre-registered rubric, pilot report, R1 update. (B) `scripts/osp_bootstrap.py` (L0: extract → plan → verify → contract), `/osp-bootstrap` command, SKILL/docs/README integration, eval extension, dogfood run on this repo.
- Out: statistical claims (n=1 per arm — pilot only); live hooks inside sub-agents (harness limitation, recorded); archex L1; npx distribution; multi-agent.

## Steps

1. Pre-register rubric + criteria (this Plan + Spec + .osp/plan.md) — evidence: docs written before results
2. Launch three arms in background — evidence: transcripts + files under E:\Projects\osp-three-arm\
3. osp_bootstrap.py v1: extraction + planning, printed — evidence: run output on this repo
4. v2: verify execution + contract.md / trajectory.jsonl — evidence: .osp/bootstrap/contract.md with real exit codes
5. /osp-bootstrap command (canonical + .trae) — evidence: files exist; repair budget documented
6. Integration: SKILL ×2, docs/README, root README, .gitignore — evidence: diffs
7. evals extension + full regression — evidence: suite green
8. Score arms (rubric), execute each todo.py, write pilot report, update R1 — evidence: docs/research/three-arm-pilot.md
9. Write-back + commit — evidence: clean tree, English commit

## Completion criteria

Mirrored into `.osp/plan.md`; the durable list lives in the Spec (evidence-gate contract).

## Risks

- Sub-agent conditioning approximates, not equals, the real plugin experience → state as limitation; no external claims (claim gate)
- L0 cannot auto-repair failures → agent-driven loop via /osp-bootstrap, budget 5, then BLOCKED escalation
- README commands could be destructive → verify whitelist (safe verbs only); installs never auto-run

## Refs

- Spec: docs/specs/2026-10-22-three-arm-and-bootstrap.md
- ADR: docs/adr/2026-10-22-docs-first-evolution-repath.md
