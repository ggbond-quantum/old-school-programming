---
name: osp-graph
description: 'Build the import-level graph decomposition (L0.5) — AST imports → Louvain communities → PageRank hubs → mermaid + DOT under .osp/context/graphs/. Zero-dependency; import-level only; the archex L1 seam replaces it when connected.'
---

# OSP Graph

Perform the following:

1. Run `python scripts/osp_graph.py` (stdlib only; always exits 0).
2. Read `.osp/context/graphs/imports.md` and present compactly:
   - Community structure — which modules cluster together (likely cohesive subsystems)
   - Hubs — top-PageRank modules (likely blast-radius centers: changes ripple widest from there)
   - Module purposes — the docstring first line per module (the "what is this" answer)
   - Isolated modules — zero local imports (standalone entry points / scripts)
   - The receipt line — nodes / edges / communities / skipped files / externals
3. State the honest boundary: **import-level** graph — no call graph, no dynamic imports, no cross-language. The archex L1 seam (full AST dependency analysis; WSL on Windows) replaces this tool when connected.
4. `imports.dot` is the renderer seam: any Graphviz consumer or the future panel can render it; never invent private formats.
5. Empty results (no importable Python files) or zero-edge graphs are valid findings — report them as-is, never invent edges.

Keep the output compact — the file carries the details.
