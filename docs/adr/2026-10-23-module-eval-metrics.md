# ADR: Module evaluation metrics (MQ / TurboMQ / MoJoFM)

- Date: 2026-10-23
- Status: accepted

## Context

The L0.5 import graph (ADR 2026-10-23-import-graph-l05) shows communities but does not score them. The user asked for a code-module evaluation layer with two literature metrics: Modularization Quality (MQ / TurboMQ) for the internal cohesion/coupling quality of a partition, and MoJoFM for the distance between the recovered partition and a reference decomposition. Constraints: stdlib only, import-level evidence, honest degradation, and no silent mixing of reference sources. The formulas are defined in Mancoridis et al. (Bunch, MQ/TurboMQ) and Wen & Tzerpos, "An effectiveness measure for software clustering algorithms" (MoJoFM).

## Decision

Ship `scripts/osp_eval.py` + `/osp-eval` as an evaluation layer on the existing import graph. Compute MQ/TurboMQ per cluster as `CF = 2μ/(2μ+ε)` and `MQ = Σ CF` (TurboMQ uses edge weights; normalized = TurboMQ / k). Compute MoJoFM as `(1 - mno/(n-|B|)) × 100` using the exact Wen–Tzerpos Move/Join distance (tags → max-overlap group candidates → maximum bipartite matching → moves + joins). Reference precedence: a valid `.osp/context/reference.json` (`{"clusters": {"label": ["module", ...]}}`) overrides the directory layout; invalid, partial, or duplicate JSON is rejected with the reason recorded in the receipt and the directory layout is used. Modules without any import edge are excluded from both partitions and counted, never scored as cohesive.

## Alternatives considered

- Use only directory structure as ground truth — rejected: it cannot express cross-directory domain decompositions and makes MoJoFM insensitive to the user's intended architecture.
- Use only a hand-written JSON reference — rejected: zero-config runs must work; a missing file would otherwise skip the metric.
- Approximate MoJo with a greedy matching heuristic — rejected: the exact group-assignment + maximum-matching algorithm is small, testable, and avoids the known 4–19% heuristic error reported by Wen & Tzerpos.
- Fold the metrics into `imports.md` — rejected: evaluation is a separate consumer; keeping it as its own report preserves the graph/DOT seam and lets either evolve independently.

## Consequences

- Positive: one command yields a comparable quality score plus a distance-to-reference score; both partitions are scored with the same graph snapshot; every number is reproducible and receipted.
- Negative / costs: TurboMQ currently equals basic MQ when the extractor dedupes import edges; weighted graphs are supported by the formula but not yet produced. MoJoFM is only as meaningful as the reference; directory fallback is coarse for flat repositories.
- Follow-ups: optionally emit per-file edge weights (call counts) to make TurboMQ differ from MQ; add a panel consumer for `module-eval.json`; revisit the reference JSON schema when multi-language extraction arrives.

## Sources

- Bunch MQ / cluster factor: [Spectral and Meta-heuristic Algorithms for Software Clustering](https://www.cs.drexel.edu/~mancors/papers/JSS04.pdf); [Reformulating Software Engineering as a Search Problem](https://cs.drexel.edu/~spiros/papers/ieesw.pdf)
- MoJoFM definition and exact Move/Join algorithm: [An effectiveness measure for software clustering algorithms](https://www.eecs.yorku.ca/~bil/publications/mojofm.pdf); [An Optimal Algorithm for MoJo Distance](https://www.computer.org/csdl/proceedings-article/icpc/2003/18830227/12OmNAk5HP0)
