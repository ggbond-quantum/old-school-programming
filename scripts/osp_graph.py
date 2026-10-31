#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:graph — import-level decomposition of a Python project (L0.5).

Standard route (reassessment 2026-10-23): extract (ast imports) -> cluster
(Louvain) -> rank (PageRank) -> emit (mermaid + DOT). Zero-dependency:
stdlib only, import-clean (no side effects on import), never raises.
Honest boundary: this is an IMPORT-level graph — no call graph, no dynamic
imports, no cross-language; the archex L1 seam (full AST dependency
analysis) stays open and replaces this tool when connected.

Outputs: .osp/context/graphs/imports.md (mermaid clusters + hubs + receipt)
and imports.dot (standard format for renderers / future panel).
"""

import ast
import io
import os
import re
import shlex
import sys
from datetime import datetime

SKIP_DIRS = {".git", ".osp", "node_modules", "__pycache__", ".venv", "venv",
             "dist", "build", ".idea", ".vscode", "target", ".pytest_cache",
             # agent/plugin/CI config dirs are not product code (dsh finding)
             ".trae", ".claude", ".agents", ".github"}


def _walk_py_files(root):
    """All .py files under root (skipping noise dirs), root-relative, sorted."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(".py"):
                found.append(os.path.relpath(os.path.join(dirpath, fn), root))
    return sorted(found)


def _module_name(rel):
    """pkg/a.py -> pkg.a ; pkg/__init__.py -> pkg"""
    no_ext = rel[:-3]
    parts = no_ext.split(os.sep)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def extract_imports(root):
    """Stage 1: walk .py files, parse imports, resolve local targets.

    Returns a dict (all sorted, deterministic):
    - nodes:        file-level module paths, posix, no extension ("pkg/a")
    - edges:        [src, dst] local imports only — src imports dst
    - externals:    node -> external top-level modules (never edges)
    - purposes:     node -> docstring first line (or honest placeholder)
    - paths:        node -> root-relative posix source path
    - skipped_files: unparseable files (still listed as nodes, imports unknown)
    """
    rels = _walk_py_files(root)
    node_of_module = {}
    pkg_modules = set()
    file_modules = set()
    for rel in rels:
        mod = _module_name(rel)
        node = mod.replace(".", "/")
        node_of_module[mod] = node
        is_pkg = rel.replace(os.sep, "/").endswith("__init__.py")
        (pkg_modules if is_pkg else file_modules).add(mod)
        # src-layout support: files under a src/ segment are also importable
        # by their dotted name relative to src (hatch/uv/flit packaging) —
        # the dsh validation miss (office -> _resources)
        parts = mod.split(".")
        if "src" in parts:
            src_mod = ".".join(parts[parts.index("src") + 1:])
            node_of_module.setdefault(src_mod, node)
            (pkg_modules if is_pkg else file_modules).add(src_mod)

    # bare-name fallback: sys.path-style imports (import tool) resolve when
    # exactly one repo module has that basename; ambiguous names stay external
    basename_index = {}
    for mod, node in node_of_module.items():
        base = mod.split(".")[-1]
        holders = basename_index.setdefault(base, [])
        if node not in holders:
            holders.append(node)

    def resolve(dotted):
        """Dotted module -> node name if local; bare names try unique basename."""
        if dotted in file_modules or dotted in pkg_modules:
            return node_of_module[dotted]
        if "." not in dotted and len(basename_index.get(dotted, [])) == 1:
            return basename_index[dotted][0]
        return None

    edges = set()
    externals = {}
    purposes = {}
    paths = {}
    skipped = 0
    for rel in rels:
        mod = _module_name(rel)
        node = node_of_module[mod]
        path = os.path.join(root, rel)
        paths[node] = rel.replace(os.sep, "/")
        purposes[node] = "(no docstring)"  # honest default until proven otherwise
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                tree = ast.parse(f.read())
        except SyntaxError:
            skipped += 1  # the file exists as a node; its imports are unknown
            purposes[node] = "(unparseable)"
            continue
        doc = ast.get_docstring(tree)
        if doc:
            first = next((ln.strip() for ln in doc.splitlines() if ln.strip()), "")
            if first:
                purposes[node] = first
        # package containing this file (pkg/__init__.py belongs to "pkg")
        if mod in pkg_modules:
            own_pkg = mod
        elif "." in mod:
            own_pkg = mod.rsplit(".", 1)[0]
        else:
            own_pkg = ""

        ext_here = externals.setdefault(node, [])

        def note_external(dotted):
            ext_here.append(dotted.split(".")[0])

        def record_target(dotted):
            """Edge to the resolved node; external only when nothing resolves."""
            target = resolve(dotted)
            if target is None:
                note_external(dotted)
            elif target != node:
                edges.add((node, target))

        for t in ast.walk(tree):
            if isinstance(t, ast.Import):
                for alias in t.names:
                    record_target(alias.name)
            elif isinstance(t, ast.ImportFrom):
                # absolute imports (level 0) resolve from the project root;
                # relative imports strip (level - 1) packages off own_pkg
                if t.level > 0:
                    base = own_pkg
                    for _ in range(t.level - 1):
                        base = base.rsplit(".", 1)[0] if "." in base else ""
                else:
                    base = ""
                prefix = base + "." + t.module if (base and t.module) else (base or t.module or "")
                for alias in t.names:
                    # most specific target first: PREFIX.name, then PREFIX;
                    # external only when BOTH fail — never double-record
                    if t.module or t.level:
                        target = resolve(prefix + "." + alias.name if prefix else alias.name)
                        if target is None:
                            target = resolve(prefix)
                        if target is None:
                            note_external(prefix if prefix else alias.name)
                        elif target != node:
                            edges.add((node, target))
                    else:
                        record_target(alias.name)

    return {
        "nodes": sorted(set(node_of_module.values())),  # src-aliases map 2 keys -> 1 node
        "edges": sorted([list(e) for e in edges]),
        "externals": {k: sorted(set(v)) for k, v in sorted(externals.items())},
        "purposes": purposes,
        "paths": paths,
        "skipped_files": skipped,
    }


def split_nodes(nodes, edges):
    """Split project nodes into (edge nodes, isolated nodes).

    One shared definition for the graph and evaluation tools: an edge node is
    any endpoint of a local import edge; isolated nodes keep the input order.
    """
    edge_nodes = set()
    for u, v in edges:
        edge_nodes.add(u)
        edge_nodes.add(v)
    return edge_nodes, [n for n in nodes if n not in edge_nodes]


def _symmetrize(edges):
    """Directed edge list -> undirected weighted adjacency (self-loops dropped)."""
    adj = {}
    for u, v in edges:
        if u == v:
            continue
        adj.setdefault(u, {})
        adj.setdefault(v, {})
        adj[u][v] = adj[u].get(v, 0) + 1
        adj[v][u] = adj[v].get(u, 0) + 1
    return adj


def _phase_one(adj, nodes, max_passes):
    """One Louvain level: local moves by modularity gain until stable.

    Gain of moving node n into community c (after removing n from its own):
    kin(n, c) - sigma(c) * k(n) / 2m  — the reduced Louvain formula, scaled
    by 2m so only sign and comparison matter. Ties keep the current choice.
    """
    degree = {n: sum(adj[n].values()) for n in nodes}
    two_m = sum(degree.values())
    comm = {n: i for i, n in enumerate(nodes)}
    sigma = {i: degree[n] for i, n in enumerate(nodes)}  # community -> degree sum
    for _ in range(max_passes):
        moved = False
        for n in nodes:
            k = degree[n]
            kin = {}
            for nb, w in adj[n].items():
                if nb != n:
                    c = comm[nb]
                    kin[c] = kin.get(c, 0) + w
            cur = comm[n]
            best_c, best_gain = cur, 0.0
            for c in sorted(kin):
                if c == cur:
                    continue
                gain = kin[c] - sigma[c] * k / two_m
                if gain > best_gain:
                    best_c, best_gain = c, gain
            if best_c != cur:
                sigma[cur] -= k
                sigma[best_c] += k
                comm[n] = best_c
                moved = True
        if not moved:
            break
    return comm


def louvain(edges, max_passes=20):
    """Stage 2: Louvain modularity optimization (two phases per level).

    Phase 1 moves nodes into the neighbor community with the best positive
    modularity gain; phase 2 aggregates communities into super-nodes and the
    loop repeats, until a level merges nothing. Deterministic: nodes and
    candidate communities are visited in sorted order.
    Returns {node: community_id}, ids renumbered 0..k-1 by smallest member.
    """
    adj = _symmetrize(edges)
    if not adj:
        return {}
    members = {n: [n] for n in adj}  # super-node -> original members
    while True:
        nodes = sorted(adj)
        comm = _phase_one(adj, nodes, max_passes)
        ids = sorted(set(comm.values()))
        if len(ids) == len(nodes):
            break  # nothing merged at this level: communities are final
        id_of = {c: i for i, c in enumerate(ids)}
        # unfold table for the aggregated level (build new, swap after)
        new_members = {i: [] for i in range(len(ids))}
        for n in nodes:
            new_members[id_of[comm[n]]].extend(members[n])
        members = new_members
        # aggregate: communities become super-nodes; intra weight -> self-loops
        next_adj = {}
        for n in nodes:
            for nb, w in adj[n].items():
                a = id_of[comm[n]]
                b = id_of[comm[nb]]
                if a not in next_adj:
                    next_adj[a] = {}
                next_adj[a][b] = next_adj[a].get(b, 0) + w
        adj = next_adj
    order = sorted(members, key=lambda c: min(members[c]))
    renum = {c: i for i, c in enumerate(order)}
    return {name: renum[c] for c in order for name in members[c]}


def pagerank(edges, damping=0.85, iterations=100, tol=1e-6):
    """Stage 3: PageRank centrality with dangling-mass redistribution.

    Standard power iteration. Nodes without out-links (dangling) spread
    their rank uniformly each step, keeping total mass at exactly 1.
    Returns {node: score}; scores sum to 1.
    """
    nodes = sorted({u for u, v in edges} | {v for u, v in edges})
    if not nodes:
        return {}
    out = {n: [] for n in nodes}
    in_links = {n: [] for n in nodes}
    for u, v in edges:
        if u == v:
            continue
        out[u].append(v)
        in_links[v].append(u)
    n_nodes = len(nodes)
    ranks = {n: 1.0 / n_nodes for n in nodes}
    for _ in range(iterations):
        dangling = sum(ranks[n] for n in nodes if not out[n])
        base = (1.0 - damping) / n_nodes + damping * dangling / n_nodes
        new = {n: base for n in nodes}
        for n in nodes:
            for j in in_links[n]:
                new[n] += damping * ranks[j] / len(out[j])
        delta = sum(abs(new[n] - ranks[n]) for n in nodes)
        ranks = new
        if delta < tol:
            break
    return ranks


def _safe_id(name):
    """Stable renderer-safe id for any node name (digit-leading gets a prefix)."""
    safe = re.sub(r"\W", "_", name)
    if not safe or safe[0].isdigit():
        safe = "n" + safe
    return safe


def render(nodes, edges, communities, ranks, hub_count=3):
    """Stage 4: emit structure as mermaid + DOT. Layout belongs to renderers.

    Returns {"mermaid": str, "dot": str, "hubs": [top-ranked node names]}.
    Labels are always double-quoted (paren/dot-safe — the osp_init lesson);
    ids are sanitized and collision-proofed; hubs (top PageRank) get a
    classDef highlight in mermaid.
    """
    nodes = list(nodes)
    used = set()
    ids = {}
    for n in nodes:
        candidate = _safe_id(n)
        suffix = 2
        while candidate in used:
            candidate = f"{_safe_id(n)}{suffix}"
            suffix += 1
        ids[n] = candidate
        used.add(candidate)
    # hubs must actually carry centrality: zero-rank nodes are never hubs
    hubs = [n for n in sorted(nodes, key=lambda n: -ranks.get(n, 0))
            if ranks.get(n, 0) > 0][:hub_count]

    comm_groups = {}
    for n in nodes:
        comm_groups.setdefault(communities.get(n, 0), []).append(n)
    comm_ids = sorted(comm_groups)

    m = ["graph TD"]
    for i, c in enumerate(comm_ids):
        group = comm_groups[c]
        title = group[0] if len(group) == 1 else f"cluster {i + 1} ({len(group)})"
        m.append(f"  subgraph C{i} [\"{title}\"]")
        for n in group:
            m.append(f"    {ids[n]}[\"{n}\"]")
        m.append("  end")
    for u, v in edges:
        m.append(f"  {ids[u]} --> {ids[v]}")
    m.append("  classDef hub fill:#ffe680,stroke:#333,stroke-width:2px")
    if hubs:
        m.append("  class " + ",".join(ids[h] for h in hubs) + " hub")

    d = ["digraph imports {"]
    for i, c in enumerate(comm_ids):
        d.append(f"  subgraph cluster_{i} {{")
        d.append(f"    label=\"cluster {i + 1}\";")
        for n in comm_groups[c]:
            d.append(f"    {ids[n]} [label=\"{n}\"];")
        d.append("  }")
    for u, v in edges:
        d.append(f"  {ids[u]} -> {ids[v]};")
    d.append("}")

    return {"mermaid": "\n".join(m), "dot": "\n".join(d), "hubs": hubs}


def regen_hint(root):
    """Regeneration command relative to the project root — foreign
    deployments run from .trae/scripts, so the hint must name itself."""
    try:
        rel = os.path.relpath(os.path.abspath(__file__), os.path.abspath(root))
        return "python " + shlex.quote(rel.replace(os.sep, "/"))
    except Exception:
        return "python scripts/osp_graph.py"


def main():
    """CLI: extract -> cluster -> rank -> emit. Always exit 0 (honest degradation)."""
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    try:
        root = os.environ.get("TRAE_PROJECT_DIR") or os.getcwd()
        now = datetime.now().isoformat(timespec="seconds")
        graphs_dir = os.path.join(root, ".osp", "context", "graphs")
        os.makedirs(graphs_dir, exist_ok=True)
        md_path = os.path.join(graphs_dir, "imports.md")
        dot_path = os.path.join(graphs_dir, "imports.dot")

        data = extract_imports(root)
        if not data["nodes"]:
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(f"# Import graph (L0.5 · {now})\n\n"
                        "> Result: no importable Python files found — nothing to analyze.\n")
            with open(dot_path, "w", encoding="utf-8") as f:
                f.write("digraph imports {}\n")
            print("Import graph written: no importable Python files found")
            sys.exit(0)

        comm = louvain(data["edges"])
        ranks = pagerank(data["edges"])
        # zero-edge nodes carry no graph structure: keep them OUT of the
        # mermaid clusters, list them in their own section instead (dsh
        # finding: defaulting them into cluster 0 polluted a real cluster)
        edge_nodes, isolated = split_nodes(data["nodes"], data["edges"])
        graph_nodes = [n for n in data["nodes"] if n in edge_nodes]
        out = render(graph_nodes, data["edges"], comm, ranks)
        n_communities = len(set(comm.values()))

        lines = [
            f"# Import graph (L0.5 · {now})",
            "",
            "> Honest boundary: **import-level** graph — stdlib `ast` imports only.",
            "> No call graph, no dynamic imports, no cross-language analysis. The",
            "> archex L1 seam (full AST dependency analysis) replaces this tool",
            "> when connected. Regenerate: `" + regen_hint(root) + "` (guided: /osp-graph).",
            "",
            "```mermaid",
            out["mermaid"],
            "```",
            "",
            "## Hubs (top PageRank — likely blast-radius centers)",
        ]
        if out["hubs"]:
            for h in out["hubs"]:
                lines.append(f"- `{h}` (PageRank {ranks.get(h, 0):.3f})")
        else:
            lines.append("- (none)")
        if isolated:
            lines += ["", "## Isolated (no local imports)"]
            for n in isolated:
                lines.append(f"- `{n}` — {data['purposes'].get(n, '(no docstring)')}")
        lines += ["", "## Module purposes (docstring first line)"]
        lines += ["| module | purpose |", "|---|---|"]
        for n in data["nodes"]:
            purpose = data["purposes"].get(n, "(no docstring)").replace("|", "\\|")
            lines.append(f"| `{n}` | {purpose} |")
        ext_total = sum(len(v) for v in data["externals"].values())
        lines += [
            "",
            "## Receipt (evidence)",
            f"- nodes: {len(data['nodes'])} (isolated: {len(isolated)}); "
            f"edges: {len(data['edges'])}; communities: {n_communities}; "
            f"skipped_files: {data['skipped_files']}",
            f"- external imports recorded (never edges): {ext_total}",
        ]
        with open(md_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        with open(dot_path, "w", encoding="utf-8") as f:
            f.write(out["dot"] + "\n")

        print(f"Import graph written: .osp/context/graphs/imports.md "
              f"({len(data['nodes'])} nodes, {len(data['edges'])} edges)")
        print(f"- communities: {n_communities}")
        if out["hubs"]:
            print("- hubs: " + ", ".join(out["hubs"]))
        print(f"- skipped files: {data['skipped_files']}; dot: .osp/context/graphs/imports.dot")
    except Exception as e:
        # Honest degradation: the graph tool never breaks the agent flow
        print(f"graph degraded: {e}")
    sys.exit(0)


if __name__ == "__main__":
    main()
