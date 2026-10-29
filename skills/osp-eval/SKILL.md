---
name: osp-eval
description: 'Evaluate module partitions (MQ / TurboMQ / MoJoFM) on top of the L0.5 import graph — recovered Louvain vs JSON/directory reference under .osp/context/metrics/. Zero-dependency; import-level only; the archex L1 seam replaces it when connected.'
---

# OSP Eval

Perform the following:

1. Run `python scripts/osp_eval.py` (stdlib only; always exits 0).
2. Read `.osp/context/metrics/module-eval.md` and present compactly:
   - Summary — recovered vs reference cluster counts, MQ / TurboMQ / normalized TurboMQ, MoJoFM score
   - MoJoFM — the Move/Join numerator and the maximum possible, plus the reference source
   - Per-cluster detail — μ (intra-cluster weight), ε (cross-cluster weight), CF for both partitions
   - Top cross-cluster import edges — where the recovered partition leaks
   - Isolated modules excluded from scoring + the receipt line
3. State the honest boundary: **import-level** graph only — no call graph, no dynamic imports, no cross-language. MQ/TurboMQ score the partition, not code quality; MoJoFM is a distance to a reference, not an absolute correctness score. The archex L1 seam replaces this tool when connected.
4. Reference precedence: `.osp/context/reference.json` shaped as `{"clusters": {"label": ["module", ...]}}` when valid; otherwise the directory layout. Invalid, partial, or duplicate JSON is rejected with the reason recorded — never silently mixed.
5. Empty or zero-edge graphs are valid findings — report no-signal as-is, never invent metrics.

Keep the output compact — the file carries the details.
