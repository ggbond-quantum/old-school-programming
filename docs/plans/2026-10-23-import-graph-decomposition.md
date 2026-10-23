# Plan: Import-graph decomposition (L0.5, zero-dependency)

- Date: 2026-10-23
- Status: active
- Related: Spec docs/specs/2026-10-23-import-graph-decomposition.md; reassessment 2026-10-23 (algorithm note §架构图拆解算法注记); ADR 2026-10-23-import-graph-l05

## Goal

Deliver the four-stage decomposition route from the reassessment report as a zero-dependency tool: AST import extraction → Louvain communities → PageRank hubs → mermaid/DOT outputs — the L0.5 between init's directory scan and the archex L1 seam, keeping the seam replaceable.

## Scope

- In: `scripts/osp_graph.py` (stdlib only, import-clean, exit 0 always); `evals/test_osp_graph.py` (TDD, 5 agreed seams); `/osp-graph` command (canonical + .trae); outputs `.osp/context/graphs/imports.md` + `imports.dot`; README/docs integration; ADR for the self-implement decision (overriding the report's "don't implement" advice, with the import-level boundary that keeps archex replaceable).
- Out: cross-language graphs, call graphs, dynamic imports, pixel-level layout (renderers own layout; we emit structure), UI.

## Steps (TDD vertical slices — red before green, one seam at a time)

1. Slice 1 `extract_imports` — evidence: fixture test green (local/external/relative/skip-broken)
2. Slice 2 `louvain` — evidence: planted partition recovered, deterministic
3. Slice 3 `pagerank` — evidence: sum=1, symmetric uniform, hub highest, dangling handled
4. Slice 4 `render` — evidence: subgraphs + classDef + quoted labels (paren-safe)
5. Slice 5 CLI e2e — evidence: files written, exit 0, empty project degrades
6. Dogfood on this repo — evidence: real graph in .osp/context/graphs/
7. Command + ADR + docs integration — evidence: files exist, evals 13/13 + unit suite green
8. Write-back: digest refresh + commit — evidence: clean tree

## Completion criteria

Mirrored into `.osp/plan.md`; durable list in the Spec.

## Risks

- Louvain subtlety (aggregation/unfolding bugs) → planted-partition tests + determinism assertion; single level suffices for repo-scale graphs
- Import resolution false positives → resolution tries submodule-then-package; unresolvable = external (recorded, not an edge)
- Mermaid rendering regressions → render seam test locks the quoting lesson

## Refs

- Spec: docs/specs/2026-10-23-import-graph-decomposition.md
