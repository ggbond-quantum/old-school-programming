# ADR: Import-level graph decomposition ships as L0.5 (self-implemented, stdlib)

- Date: 2026-10-23
- Status: accepted

## Context

The 2026-10-23 reassessment report (§架构图拆解算法注记) advised against self-implementing the decomposition route ("define the standard formats; let archex own the algorithms"). The user directed implementation the same day, under TDD, with seams confirmed up front (extract / louvain / pagerank / render / CLI end-to-end) and Louvain as the clustering stage. Standing constraints: zero-dependency core that never fails; project lesson "don't self-build a complete repo analyzer — compose mature tools"; Windows where archex requires WSL.

## Decision

Ship the four-stage route as `scripts/osp_graph.py` (stdlib only): `ast` import extraction (dotted resolution + unique-basename fallback for sys.path-style imports), two-phase Louvain, PageRank with dangling-mass redistribution, and mermaid + DOT emission. Position it as **L0.5** — one level deeper than init's directory scan, strictly shallower than archex L1. Outputs (`imports.md` + `imports.dot`) are regenerable and gitignored; `.dot` is the stable renderer/panel seam.

## Alternatives considered

- Wait for archex L1 — why not chosen: archex is unconnected and needs WSL on Windows; the standard route fits in ~350 lines of stdlib and unblocks `/osp-graph` on every host now.
- Full analyzer (call graphs, cross-language, blast radius) — why not chosen: the "don't self-build a complete analyzer" lesson stands; L0.5 stays import-level, honestly receipted, and replaceable at the seam.

## Consequences

- Positive: zero-dependency import graphs everywhere; files-as-interface holds (dot/mermaid); 18 unit tests lock the route with planted-partition expectations; dogfood found two real defects (base-dotted absolute/relative confusion, basename-style imports) that would otherwise ship silently.
- Negative / costs: import-level misses call graphs and dynamic imports (stated in every artifact's receipt); ~350 lines + tests to maintain; the report's "don't implement" advice is superseded (recorded here).
- Follow-ups: when archex L1 connects it supersedes osp_graph (keep the .dot seam stable); the future panel renders imports.dot; zero-edge findings are honest signals, not failures.
