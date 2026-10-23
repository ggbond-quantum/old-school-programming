# Spec: Import-graph decomposition (L0.5)

- Date: 2026-10-23
- Status: satisfied
- traces_to: docs/research/2026-10-23-docker-memory-hub-reassessment.md §架构图拆解算法注记 (user directive: implement the standard route; TDD skill; seams confirmed by user 2026-10-23)
- Tech refs: ADR 2026-10-23-import-graph-l05; osp_init L0 patterns (receipt honesty, mermaid quoting)

## Background

The reassessment report sketched the four-stage decomposition route (extract → cluster → rank → emit) but advised not self-implementing. The user directed implementation with TDD; seams agreed: extract_imports / louvain / pagerank / render / CLI end-to-end, all tested; clustering = Louvain. Boundary: import-level graph only (stdlib `ast`), NOT archex-level full dependency analysis — the archex L1 seam stays open and this tool stays replaceable.

## Acceptance criteria

- [x] S1 `extract_imports(root)` resolves local imports (absolute, `from X import y` submodule-then-package, relative `from . import z`, sys.path-style bare names via unique basename) to file-level edges; non-local imports recorded as externals (never edges); unparseable files counted as skipped yet still listed as nodes (honest receipt)
- [x] S2 `louvain(edges)` recovers planted partitions (two triangles + one bridge → exactly 2 communities) and the star's single-community optimum; deterministic across runs. The bare-clique case is deliberately NOT asserted: modularity's resolution limit makes its optimum ambiguous (the criterion as first drafted said "single clique → 1 community"; corrected before close for theoretical soundness)
- [x] S3 `pagerank(edges)` converges: scores sum to 1; symmetric pair → uniform; in-hub strictly highest; dangling-node mass redistributed without breaking the sum
- [x] S4 `render(nodes, edges, communities, ranks)` emits mermaid with subgraph clusters + `classDef` hub highlighting + double-quoted labels (paren-safe; the osp_init rendering lesson locked by test) and DOT with `subgraph cluster` blocks; zero-rank nodes are never listed as hubs (dogfood finding)
- [x] S5 CLI end-to-end: `python scripts/osp_graph.py` writes `.osp/context/graphs/imports.md` + `imports.dot` and exits 0 on a fixture project; empty project → honest no-signal note, still exit 0; the md states the L0.5 honest boundary
- [x] S6 Zero-dependency: stdlib imports only; module import has no side effects (stdout wrapping inside main)
- [x] S7 TDD discipline held: every slice went red before green (test file grew incrementally, not bulk); full suite 18/18 green at close; existing evals 13/13 unaffected
- [x] S8 `/osp-graph` command exists (canonical + .trae); root README (usage block + architecture tree + roadmap note: L0.5 delivered, archex seam still open) + docs/README updated; evals README mentions the second test runner
- [x] S9 ADR 2026-10-23-import-graph-l05 records the decision to ship an import-level graph despite the "don't self-implement" advice, with the replaceability boundary

## Write-back check

- [x] ADR needed? Yes (S9) — reversal of a documented recommendation
- [x] Conventions changed? No — follows osp_init receipt/quoting patterns
- [x] Structure changed? Yes (new script/test/command) → digest refreshed before commit
- [x] Commit in English; `.osp/plan.md` all checked; this Spec → satisfied
