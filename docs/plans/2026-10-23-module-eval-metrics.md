# Plan: Module evaluation metrics (MQ / TurboMQ / MoJoFM)

- Date: 2026-10-23
- Status: done
- Related: Spec docs/specs/2026-10-23-module-eval-metrics.md; ADR docs/adr/2026-10-23-module-eval-metrics.md (planned)

## Goal

Add an optional evaluation layer on top of the L0.5 import graph: score the recovered Louvain partition and a reference decomposition with MQ/TurboMQ, and measure their distance with MoJoFM, exposed as `/osp-eval`.

## Scope

- In: a new stdlib-only `scripts/osp_eval.py` reusing `osp_graph.extract_imports` / `louvain`; directory-derived reference plus optional `.osp/context/reference.json`; markdown + JSON report; `/osp-eval`; tests and docs.
- Out: call graph, dynamic imports, cross-language analysis, archex L1 integration, automatic refactoring advice, and any non-Python entity extraction.

## Steps

1. Pin metric definitions to the literature and write failing seam tests — evidence: `python evals/test_osp_eval.py` fails on the first seam.
2. Implement per-cluster μ/ε/CF and MQ/TurboMQ — evidence: hand-worked fixture matches independent literals.
3. Implement directory and JSON reference loading — evidence: directory mapping + JSON priority/fallback tests green.
4. Implement exact MoJo distance and MoJoFM — evidence: hand-worked 6-object example gives 3 moves / 25%.
5. Emit markdown + JSON and wire `/osp-eval` — evidence: fixture CLI writes both files, exit 0; empty project reports no signal.
6. Write-back: ADR, README/docs updates, `python scripts/osp_init.py`, English commit — evidence: digest refreshed, suite green, spec satisfied.

## Completion criteria

- [x] S1 per-cluster μ/ε/CF + MQ/TurboMQ/normalized, isolated nodes excluded and counted
- [x] S2 directory reference partition from module paths, deterministic
- [x] S3 JSON reference priority with strict validation and directory fallback receipt
- [x] S4 exact MoJo distance (tags → max-overlap candidates → maximum matching → moves + joins)
- [x] S5 MoJoFM = (1 - mno/(n-|B|))×100 with degenerate-case policy
- [x] S6 markdown + JSON report with summary, per-cluster detail, top cross-cluster edges, receipt
- [x] S7 `/osp-eval` command (canonical + `.trae`) and zero-dependency CLI
- [x] S8 TDD red→green discipline held; full suite green; existing evals unaffected
- [x] S9 ADR written; docs and digest refreshed; English commit

## Risks

- Metric-definition ambiguity → formulas pinned to Bunch (MQ/TurboMQ) and Wen–Tzerpos (MoJo/MoJoFM) in the Spec and ADR.
- Isolated modules have no structural evidence → excluded from both partitions and reported, never scored as cohesive.
- Reference JSON coverage gaps could silently skew MoJoFM → strict validation, explicit fallback reason in the receipt.
- Louvain partition instability would make deltas noisy → the existing deterministic visit order is reused; the report records the graph snapshot.

## Refs

- Spec: docs/specs/2026-10-23-module-eval-metrics.md
- ADR: docs/adr/2026-10-23-module-eval-metrics.md
- Formula sources: Mancoridis et al. (Bunch MQ); Wen & Tzerpos, "An effectiveness measure for software clustering algorithms" (MoJoFM).
