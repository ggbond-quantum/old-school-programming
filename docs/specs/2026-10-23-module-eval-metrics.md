# Spec: Module evaluation metrics (MQ / TurboMQ / MoJoFM)

- Date: 2026-10-23
- Status: satisfied
- traces_to: docs/plans/2026-10-23-module-eval-metrics.md (user directive 2026-10-23: add module evaluation on top of the import graph; TDD; English commits)
- Tech refs: docs/specs/2026-10-23-import-graph-decomposition.md (reuse `extract_imports` / `louvain`); ADR 2026-10-23-module-eval-metrics

## Background

The L0.5 import graph currently shows structure but does not score it. This spec adds an evaluation layer: MQ/TurboMQ measure the cohesion/coupling quality of a partition; MoJoFM measures how far the recovered Louvain partition is from a reference decomposition. The reference comes from `.osp/context/reference.json` when valid, otherwise from the directory layout. The tool stays import-level and stdlib-only; the archex L1 seam remains open.

## Acceptance criteria

- [x] S1 `partition_metrics(nodes, edges, partition)` returns per-cluster μ (intra-cluster weight), ε (cross-cluster weight), CF = 2μ/(2μ+ε) (0 when the denominator is 0), MQ (unweighted edges), TurboMQ (weighted edges), and normalized TurboMQ = TurboMQ / cluster count. A hand-worked fixture matches independent literals; nodes with no edge are excluded from scoring and counted in the receipt.
- [x] S2 `directory_partition(nodes, paths)` maps each module to its containing directory (`pkg/sub/a` → `pkg/sub`; root module → `.`; package `__init__` → its package directory), deterministically sorted.
- [x] S3 `load_reference(root, nodes, paths)` prefers `.osp/context/reference.json` shaped as `{"clusters": {"label": ["module", ...]}}`; invalid JSON, duplicate membership, or missing evaluable nodes fall back to the directory partition with the exact reason recorded; the chosen source and notes appear in the report receipt.
- [x] S4 `mojo_distance(source, target)` implements the Wen–Tzerpos exact distance: tag objects by target cluster, assign each source cluster to a max-overlap target group, maximize non-empty groups with a maximum bipartite matching, then `mno = n - Σ max(v) + l - g`. The hand-worked 6-object example yields 3 moves.
- [x] S5 `mojofm(source, target)` returns `(1 - mno/(n - |target|)) × 100`; identical partitions → 100; when `n == |target|` (all-singleton reference) → 100 if identical, else 0, with the degenerate reason recorded. In the CLI path it never raises or emits NaN; mismatched object sets raise `ValueError` before scoring (unreachable from the CLI, which always passes the same node set).
- [x] S6 CLI writes `.osp/context/metrics/module-eval.md` and `module-eval.json` with: recovered + reference summary (clusters, MQ, TurboMQ, normalized TurboMQ), MoJoFM score with numerator/denominator, per-cluster detail for both partitions, top cross-cluster import edges, isolated/skipped counts, and the L0.5 honest boundary. A fixture project and an empty project both exit 0; the empty case writes an honest no-signal note.
- [x] S7 `/osp-eval` exists in both `commands/` and `.trae/commands/`; `scripts/osp_eval.py` uses stdlib only, has no import side effects, and reuses `osp_graph` rather than duplicating import extraction or clustering.
- [x] S8 TDD discipline held: each slice failed before its implementation; `python evals/test_osp_eval.py` and `python evals/test_osp_graph.py` are green; `python evals/run_evals.py` is unaffected.
- [x] S9 Write-back complete: ADR 2026-10-23-module-eval-metrics records the metric definitions and reference policy; root README + docs/README mention `/osp-eval`; `python scripts/osp_init.py` refreshed the digest; commit message in English; this Spec → satisfied.

## Write-back check

- [x] New architectural decision made? → ADR (metric formulas + reference precedence)
- [x] Conventions or architecture changed? → no TRD for T-medium; note in ADR
- [x] Project structure changed? → `python scripts/osp_init.py`
