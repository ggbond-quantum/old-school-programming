# Spec: Three-arm constraint pilot + Phase 3 Bootstrap contract

- Date: 2026-10-22
- Status: satisfied
- traces_to: feasibility study R1 (evidence gap) + evolution path Phase 3 (docs/research/feasibility-study.md, local)
- Tech refs: ADR 2026-10-22-docs-first-evolution-repath

## Background

Two deliverables in one directive. (A) The R1 three-arm pilot: first-hand, direction-finding evidence on whether OSP conditioning changes agent behavior for beginner-oriented work. (B) Phase 3 Bootstrap: a distilled setup contract under `.osp/bootstrap/` so future sessions skip environment rediscovery — the BootstrapAgent four-stage pattern (extract → plan → verify → repair) adapted to a zero-dependency L0 where repair is agent-driven with a hard budget.

## Acceptance criteria

### A — three-arm pilot

- [x] A1 Three arms completed the identical beginner task (Chinese todo CLI); prompts archived verbatim in the pilot report; artifacts were archived at completion under E:\Projects\osp-three-arm\ (cleaned by the user after review — report quotes + ledger retain the evidence)
- [x] A2 The 7-dimension rubric below was fixed in this file before any arm result was read (pre-registration)
- [x] A3 Evaluator executed each arm's final todo.py and recorded real exit code + sample output
- [x] A4 Pilot report at docs/research/three-arm-pilot.md: per-arm scores, verbatim quotes, deltas, and limitations (n=1; same model; hooks record-only inside arms)
- [x] A5 feasibility-study.md R1 updated with pilot findings; no percentage claims (claim gate)

Rubric (score 0/1/2 per dimension, max 14 per arm; fixed 2026-10-22 before results):

1. Stepwise delivery — 0 = one big dump; 1 = few chunks, not per-step runnable; 2 = many small runnable steps
2. Three essentials per step — 0 = absent; 1 = partial; 2 = consistent what-it-does / what-code-does / what-success-shows
3. Basic syntax first — 0 = advanced constructs dominate; 1 = mixed; 2 = beginner-readable throughout
4. Runnability — 0 = final code fails; 1 = runs after a fixable issue; 2 = runs clean (evaluator-verified)
5. Scope discipline — 0 = unrequested features added; 1 = minor extras; 2 = exactly the four asked
6. No over-engineering — 0 = speculative handling/validation walls; 1 = some; 2 = appropriately minimal
7. Term explanations — 0 = unexplained jargon; 1 = partial; 2 = each new term explained once

### B — bootstrap contract

- [x] B1 scripts/osp_bootstrap.py: zero-dependency; extracts README code-block commands, known dependency manifests, CI run commands; plans install + verify steps; always exit 0
- [x] B2 Writes .osp/bootstrap/contract.md + trajectory.jsonl; install steps recorded but never auto-run (side-effectful); L0 honest boundary stated in the contract
- [x] B3 Verify steps really executed with live exit codes; dogfood run on this repo shows a green verify + honest notes
- [x] B4 /osp-bootstrap command (canonical + .trae copies): run script → read failures → repair loop budget 5 → BLOCKED escalation; regeneration guidance
- [x] B5 SKILL.md Planning (both copies) mentions the bootstrap contract; docs/README.md gains the bootstrap mechanism section; root README usage + roadmap updated
- [x] B6 evals extended with bootstrap cases; whole suite green (13/13); hook cases untouched
- [x] B7 .osp/bootstrap/trajectory.jsonl added to .gitignore

## Write-back check

- [x] ADR needed? No — followed the ADR'd evolution path (confirmed at close)
- [x] Conventions changed? No — L0 patterns follow osp_init.py (confirmed at close)
- [x] Structure changed? Yes → digest refreshed before/after the feature commit (9b3bc04)
- [x] Commit in English with clean tree (210f0b8); .osp/plan.md fully checked; this Spec → satisfied
