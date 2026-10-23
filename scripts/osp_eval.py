#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:eval — module evaluation metrics on top of the L0.5 import graph.

Scores a partition with MQ / TurboMQ (cohesion vs coupling) and compares the
recovered Louvain partition with a reference decomposition via MoJoFM.
Reference source: .osp/context/reference.json when valid, else the directory
layout. Stdlib only; import-level graph only (the archex L1 seam stays open).
"""

import io
import json
import os
import sys
from datetime import datetime

import osp_graph


def _weighted_pairs(edges):
    """Directed edge list -> {unordered pair: weight} (self-loops dropped).

    TurboMQ uses these weights: a pair imported twice contributes 2. Basic MQ
    ignores multiplicity and counts each distinct unordered pair once.
    """
    weights = {}
    for u, v in edges:
        if u != v:
            pair = (u, v) if u < v else (v, u)
            weights[pair] = weights.get(pair, 0) + 1
    return weights


def _cluster_scores(pairs, partition, labels):
    """Internal helper: mu/epsilon per cluster for one graph weighting."""
    mu = {label: 0 for label in labels}
    epsilon = {label: 0 for label in labels}
    for (u, v), weight in pairs.items():
        if u not in partition or v not in partition:
            continue
        cu, cv = partition[u], partition[v]
        if cu == cv:
            mu[cu] += weight
        else:
            epsilon[cu] += weight
            epsilon[cv] += weight
    return mu, epsilon


def partition_metrics(nodes, edges, partition):
    """Basic MQ: per-cluster cohesion (mu), coupling (epsilon), cluster factor.

    A cluster factor is CF = 2*mu / (2*mu + epsilon): 1.0 when a cluster has
    no cross-cluster edges, approaching 0 when coupling dominates. MQ is the
    sum of CF over clusters. Nodes without any import edge carry no structural
    evidence and are excluded from scoring (counted in the receipt).
    """
    weights = _weighted_pairs(edges)
    basic_pairs = {pair: 1 for pair in weights}
    edge_nodes, isolated = osp_graph.split_nodes(nodes, edges)

    scored = [n for n in nodes if n in partition and n in edge_nodes]
    excluded_isolated = len(isolated)
    unassigned = len([n for n in edge_nodes if n not in partition])

    labels = sorted({partition[n] for n in scored})
    size = {label: 0 for label in labels}
    for n in scored:
        size[partition[n]] += 1
    mu, epsilon = _cluster_scores(basic_pairs, partition, labels)
    mu_turbo, epsilon_turbo = _cluster_scores(weights, partition, labels)

    factors = {}
    for label in labels:
        mu_i = mu[label]
        eps_i = epsilon[label]
        denom = 2 * mu_i + eps_i
        mu_t = mu_turbo[label]
        eps_t = epsilon_turbo[label]
        denom_t = 2 * mu_t + eps_t
        factors[label] = {
            "size": size[label],
            "mu": mu_i,
            "epsilon": eps_i,
            "cf": (2.0 * mu_i / denom) if denom else 0.0,
            "mu_turbo": mu_t,
            "epsilon_turbo": eps_t,
            "cf_turbo": (2.0 * mu_t / denom_t) if denom_t else 0.0,
        }

    turbomq = sum(f["cf_turbo"] for f in factors.values())
    return {
        "clusters": len(labels),
        "mq": sum(f["cf"] for f in factors.values()),
        "turbomq": turbomq,
        "normalized_turbomq": (turbomq / len(labels)) if labels else 0.0,
        "cluster_factors": factors,
        "scored_nodes": len(scored),
        "excluded_isolated": excluded_isolated,
        "unassigned": unassigned,
    }


def directory_partition(nodes, paths):
    """Reference decomposition from the directory layout (fallback).

    A module maps to its containing directory: pkg/a -> pkg, pkg/sub/b ->
    pkg/sub, and a root-level module -> ".". Package __init__ files keep their
    package directory because `paths` carries the real file path.
    """
    result = {}
    for node in sorted(nodes):
        rel = paths.get(node, "")
        directory = os.path.dirname(rel).replace(os.sep, "/")
        result[node] = directory or "."
    return result


def load_reference(root, nodes, paths):
    """Choose the reference decomposition: valid JSON first, directory second.

    Returns (partition, source, notes). source is "json" or "directory";
    notes carries the acceptance/fallback reason for the report receipt.
    """
    ref_path = os.path.join(root, ".osp", "context", "reference.json")
    if not os.path.isfile(ref_path):
        return (directory_partition(nodes, paths), "directory",
                ["no .osp/context/reference.json; using the directory layout"])

    def reject(reason):
        return (directory_partition(nodes, paths), "directory",
                [f"reference.json rejected: {reason}",
                 "using the directory layout"])

    try:
        with open(ref_path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        return reject(f"unreadable ({exc})")
    if not isinstance(data, dict):
        return reject("top-level value must be an object")
    clusters = data.get("clusters")
    if not isinstance(clusters, dict) or not clusters:
        return reject("'clusters' must be a non-empty object")

    node_set = set(nodes)
    seen = set()
    partition = {}
    problems = []
    for label, members in clusters.items():
        if not isinstance(label, str) or not label.strip():
            problems.append("cluster labels must be non-empty strings")
            continue
        if not isinstance(members, list) or not members:
            problems.append(f"cluster '{label}' must be a non-empty list")
            continue
        for node in members:
            if not isinstance(node, str) or not node:
                problems.append(f"cluster '{label}' has a non-string module")
                continue
            if node in seen:
                problems.append(
                    f"module '{node}' appears more than once "
                    "(duplicate membership)")
            seen.add(node)
            if node not in node_set:
                problems.append(
                    f"module '{node}' is not an evaluable node")
            else:
                partition[node] = label

    missing = sorted(node_set - seen)
    if missing:
        preview = ", ".join(missing[:5])
        if len(missing) > 5:
            preview += f", ... ({len(missing)} total)"
        problems.append(f"missing evaluable nodes: {preview}")

    if problems:
        return reject("; ".join(problems))
    return (partition, "json",
            [f"reference.json accepted: {len(clusters)} clusters, "
             f"{len(partition)} modules"])


def _max_matching(candidates):
    """Maximum bipartite matching size (Kuhn's augmenting-path algorithm).

    `candidates[i]` lists the right-side groups cluster i may join. The size
    is the maximum number of source clusters that can land in distinct groups.
    """
    match_right = {}

    def augment(left, seen):
        for right in candidates[left]:
            if right in seen:
                continue
            seen.add(right)
            if right not in match_right or augment(match_right[right], seen):
                match_right[right] = left
                return True
        return False

    matched = 0
    for left in range(len(candidates)):
        if augment(left, set()):
            matched += 1
    return matched


def mojo_distance(source, target):
    """Exact MoJo distance from `source` to `target` (Wen & Tzerpos 2003).

    Each source cluster is tagged by the target clusters its objects belong to;
    it may be assigned to any target group with the maximum overlap. Maximizing
    the number of non-empty groups (bipartite matching) minimizes the joins:
    moves = n - sum(max overlap); joins = source clusters - matched groups.
    """
    if set(source) != set(target):
        raise ValueError(
            "source and target must partition the same set of objects")

    target_labels = sorted(set(target.values()))
    target_index = {label: i for i, label in enumerate(target_labels)}
    groups = {}
    for node, label in source.items():
        groups.setdefault(label, []).append(node)
    source_labels = sorted(groups)

    candidates = []
    total_kept = 0
    for source_label in source_labels:
        counts = [0] * len(target_labels)
        for node in groups[source_label]:
            counts[target_index[target[node]]] += 1
        best = max(counts)
        total_kept += best
        candidates.append([i for i, count in enumerate(counts)
                           if count == best and count > 0])

    matched_groups = _max_matching(candidates)
    n = len(source)
    moves = n - total_kept
    joins = len(source_labels) - matched_groups
    return moves + joins


def mojofm(source, target):
    """MoJoFM similarity of `source` to the reference `target`, 0..100.

    MoJoFM = (1 - mno(A,B) / max_mno) * 100, where max_mno = n - |B| is the
    farthest possible partition from B (every object in its own cluster).
    When the reference is already all singletons the denominator is zero;
    identical partitions stay 100, anything else is reported as 0 with the
    degenerate reason rather than dividing by zero. Both partitions must cover
    the same object set — mojo_distance enforces that precondition.
    """
    n = len(source)
    target_clusters = len(set(target.values()))
    max_mno = n - target_clusters
    mno = mojo_distance(source, target)
    if max_mno <= 0:
        return {
            "score": 100.0 if mno == 0 else 0.0,
            "mno": mno,
            "max_mno": max_mno,
            "note": ("degenerate denominator: the reference has one cluster "
                     "per object"),
        }
    return {
        "score": (1.0 - mno / max_mno) * 100.0,
        "mno": mno,
        "max_mno": max_mno,
        "note": "",
    }


BOUNDARY = (
    "import-level graph only (stdlib `ast` imports); no call graph, no dynamic "
    "imports, no cross-language analysis — the archex L1 seam replaces this "
    "tool when connected. MQ/TurboMQ score the partition, not code quality; "
    "MoJoFM is a distance to a reference, not an absolute correctness score."
)


def _cross_edges(edges, partition, limit=10):
    """Cross-cluster import edges, sorted; returns (top rows, total count)."""
    crossing = []
    for u, v in edges:
        if u in partition and v in partition and partition[u] != partition[v]:
            crossing.append({
                "from": u,
                "to": v,
                "from_cluster": partition[u],
                "to_cluster": partition[v],
            })
    crossing.sort(key=lambda e: (e["from_cluster"], e["to_cluster"],
                                 e["from"], e["to"]))
    return crossing[:limit], len(crossing)


def evaluate_project(root):
    """Extract the import graph, recover a partition, and score both partitions."""
    data = osp_graph.extract_imports(root)
    edge_nodes, isolated = osp_graph.split_nodes(data["nodes"], data["edges"])
    edge_nodes = sorted(edge_nodes)
    weights = _weighted_pairs(data["edges"])
    unit_weights = all(weight == 1 for weight in weights.values())
    result = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "project": os.path.basename(os.path.normpath(root)),
        "status": "ok",
        "boundary": BOUNDARY,
        "graph": {
            "nodes": len(data["nodes"]),
            "edges": len(data["edges"]),
            "isolated": isolated,
            "skipped_files": data["skipped_files"],
            "unit_weights": unit_weights,
        },
        "reference": {
            "source": "none",
            "path": ".osp/context/reference.json",
            "notes": [],
        },
        "partitions": {},
        "mojofm": None,
        "cross_edges": [],
        "cross_edge_count": 0,
    }
    if not edge_nodes:
        result["status"] = "no_signal"
        return result

    communities = osp_graph.louvain(data["edges"])
    recovered = {node: f"C{communities[node] + 1}" for node in edge_nodes}
    reference, ref_source, ref_notes = load_reference(
        root, edge_nodes, data.get("paths", {}))

    result["reference"] = {
        "source": ref_source,
        "path": ".osp/context/reference.json",
        "notes": ref_notes,
    }
    result["partitions"] = {
        "recovered": partition_metrics(data["nodes"], data["edges"], recovered),
        "reference": partition_metrics(data["nodes"], data["edges"], reference),
    }
    result["mojofm"] = mojofm(recovered, reference)
    result["cross_edges"], result["cross_edge_count"] = _cross_edges(
        data["edges"], recovered)
    return result


def _md_label(label):
    """Escape a cluster label for a markdown table cell."""
    return str(label).replace("|", "\\|")


def _factor_rows(factors):
    rows = []
    for label in sorted(factors):
        factor = factors[label]
        rows.append(
            f"| `{_md_label(label)}` | {factor['size']} | {factor['mu']} | "
            f"{factor['epsilon']} | {factor['cf']:.3f} | "
            f"{factor['cf_turbo']:.3f} |")
    return rows


def render_markdown(result):
    """Render the evaluation result as a compact markdown report."""
    lines = [
        f"# Module evaluation (L0.5 · {result['generated']})",
        "",
        f"> Honest boundary: {result['boundary']}",
        "",
    ]
    graph = result["graph"]
    if result["status"] == "no_signal":
        lines += [
            "## Result",
            "",
            "- No import edges found: nothing to score. This is a valid "
            "finding, not an error.",
            "",
            "## Receipt",
            f"- nodes: {graph['nodes']}; edges: 0; isolated: "
            f"{len(graph['isolated'])}; skipped files: "
            f"{graph['skipped_files']}",
        ]
        return "\n".join(lines) + "\n"

    recovered = result["partitions"]["recovered"]
    reference = result["partitions"]["reference"]
    mojo = result["mojofm"]
    ref_label = "JSON" if result["reference"]["source"] == "json" else "directory"
    lines += [
        "## Summary",
        "",
        "| Partition | Clusters | MQ (basic) | TurboMQ | Normalized TurboMQ | MoJoFM vs reference |",
        "|---|---|---|---|---|---|",
        f"| Recovered (Louvain) | {recovered['clusters']} | "
        f"{recovered['mq']:.3f} | {recovered['turbomq']:.3f} | "
        f"{recovered['normalized_turbomq']:.3f} | {mojo['score']:.1f}% |",
        f"| Reference ({ref_label}) | {reference['clusters']} | "
        f"{reference['mq']:.3f} | {reference['turbomq']:.3f} | "
        f"{reference['normalized_turbomq']:.3f} | — |",
        "",
        "## MoJoFM",
        "",
        f"- score: **{mojo['score']:.1f}%** (target 100%)",
        f"- MoJo distance: {mojo['mno']} move/join operations; maximum "
        f"possible: {mojo['max_mno']}",
    ]
    if mojo["note"]:
        lines.append(f"- note: {mojo['note']}")
    if recovered["mq"] > reference["mq"] and mojo["score"] < 100.0:
        lines.append(
            f"- interpretation: the recovered partition scores higher than the "
            f"reference (MQ {recovered['mq']:.3f} vs {reference['mq']:.3f}); a "
            "low MoJoFM here means the decompositions differ, not that the "
            "recovered one is worse.")
    lines += [
        "",
        "## Recovered partition (Louvain)",
        "",
        "| Cluster | Size | μ | ε | CF | CF (TurboMQ) |",
        "|---|---|---|---|---|---|",
    ]
    lines += _factor_rows(recovered["cluster_factors"])
    lines += [
        "",
        "## Reference partition",
        "",
        "| Cluster | Size | μ | ε | CF | CF (TurboMQ) |",
        "|---|---|---|---|---|---|",
    ]
    lines += _factor_rows(reference["cluster_factors"])
    lines += [
        "",
        "## Top cross-cluster import edges (recovered partition)",
        "",
    ]
    if result["cross_edges"]:
        lines += ["| From | To | From cluster | To cluster |",
                  "|---|---|---|---|"]
        for edge in result["cross_edges"]:
            lines.append(
                f"| `{edge['from']}` | `{edge['to']}` | "
                f"`{_md_label(edge['from_cluster'])}` | "
                f"`{_md_label(edge['to_cluster'])}` |")
    else:
        lines.append("- (none — the recovered partition has no cross-cluster edges)")

    if graph["isolated"]:
        lines += ["", "## Isolated (excluded from scoring)", ""]
        for node in graph["isolated"][:10]:
            lines.append(f"- `{node}`")
        if len(graph["isolated"]) > 10:
            lines.append(f"- ... ({len(graph['isolated'])} total)")

    lines += [
        "",
        "## Receipt (evidence)",
        f"- graph: nodes {graph['nodes']}, edges {graph['edges']}, isolated "
        f"{len(graph['isolated'])}, skipped files {graph['skipped_files']}",
        f"- scored nodes: {recovered['scored_nodes']}; excluded isolated: "
        f"{recovered['excluded_isolated']}; unassigned: "
        f"{recovered['unassigned']}",
        f"- reference source: {result['reference']['source']} "
        "(`.osp/context/reference.json` when valid)",
        f"- cross-cluster edges: {result['cross_edge_count']} "
        f"(top {len(result['cross_edges'])} shown)",
    ]
    for note in result["reference"]["notes"]:
        lines.append(f"- reference note: {note}")
    if graph["unit_weights"]:
        lines.append(
            "- weights: all import edges are deduplicated (weight 1); "
            "TurboMQ equals MQ in this run.")
    lines += [
        "- MQ = Σ 2μ/(2μ+ε) over clusters (μ = intra-cluster edge weight, "
        "ε = cross-cluster weight); TurboMQ uses weighted edges; normalized "
        "= TurboMQ / k.",
        "- MoJoFM = (1 - mno/(n-|B|)) × 100; mno is the exact Move/Join "
        "distance (Wen & Tzerpos).",
    ]
    return "\n".join(lines) + "\n"


def main():
    """CLI: evaluate -> write markdown + JSON under .osp/context/metrics/."""
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")
    try:
        root = os.environ.get("TRAE_PROJECT_DIR") or os.getcwd()
        result = evaluate_project(root)
        metrics_dir = os.path.join(root, ".osp", "context", "metrics")
        os.makedirs(metrics_dir, exist_ok=True)
        md_path = os.path.join(metrics_dir, "module-eval.md")
        json_path = os.path.join(metrics_dir, "module-eval.json")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(render_markdown(result))
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            f.write("\n")

        if result["status"] == "no_signal":
            print("Module eval written: no import edges — nothing to score")
            print(f"- files: {md_path}, {json_path}")
        else:
            recovered = result["partitions"]["recovered"]
            reference = result["partitions"]["reference"]
            mojo = result["mojofm"]
            print("Module eval written: .osp/context/metrics/module-eval.md "
                  "(+ .json)")
            print(f"- recovered: {recovered['clusters']} clusters, TurboMQ "
                  f"{recovered['turbomq']:.3f} (normalized "
                  f"{recovered['normalized_turbomq']:.3f})")
            print(f"- reference: {reference['clusters']} clusters, TurboMQ "
                  f"{reference['turbomq']:.3f} (normalized "
                  f"{reference['normalized_turbomq']:.3f})")
            print(f"- MoJoFM: {mojo['score']:.1f}% (mno {mojo['mno']} / max "
                  f"{mojo['max_mno']}); reference source: "
                  f"{result['reference']['source']}")
            print(f"- isolated excluded: {len(result['graph']['isolated'])}; "
                  f"skipped files: {result['graph']['skipped_files']}")
    except Exception as exc:
        # Honest degradation: evaluation never breaks the agent flow
        print(f"eval degraded: {exc}")
    sys.exit(0)


if __name__ == "__main__":
    main()
