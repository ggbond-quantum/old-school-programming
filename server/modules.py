"""Module snapshots: reuse the import graph, store one current snapshot."""

from datetime import datetime, timezone
from pathlib import Path

from scripts.osp_graph import extract_imports, louvain, pagerank, split_nodes


def _degrees(edges: list) -> dict:
    """Undirected neighbour count per node."""
    neighbours: dict[str, set] = {}
    for source, target in edges:
        if source == target:
            continue
        neighbours.setdefault(source, set()).add(target)
        neighbours.setdefault(target, set()).add(source)
    return {name: len(peers) for name, peers in neighbours.items()}


def refresh_modules(conn, root: Path) -> dict:
    """Analyse the repository and replace the stored snapshot."""
    graph = extract_imports(str(root))
    nodes = graph["nodes"]
    edges = graph["edges"]
    communities = louvain(edges)
    ranks = pagerank(edges)
    edge_nodes, isolated_nodes = split_nodes(nodes, edges)
    isolated_set = set(isolated_nodes)
    degrees = _degrees(edges)

    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    receipt = (
        f"python imports: {len(nodes)} nodes, {len(edges)} edges, "
        f"{len(isolated_nodes)} isolated"
    )

    with conn:
        conn.execute("DELETE FROM graph_snapshots")
        cursor = conn.execute(
            """
            INSERT INTO graph_snapshots (
                generated_at, source, node_count, edge_count, isolated_count, receipt
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                generated_at,
                "scripts.osp_graph.extract_imports",
                len(nodes),
                len(edges),
                len(isolated_nodes),
                receipt,
            ),
        )
        snapshot_id = cursor.lastrowid
        conn.executemany(
            """
            INSERT INTO modules (
                snapshot_id, module, purpose, community, rank, degree, isolated, path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    snapshot_id,
                    node,
                    graph["purposes"].get(node, ""),
                    None if node in isolated_set else communities.get(node),
                    ranks.get(node, 0.0),
                    degrees.get(node, 0),
                    1 if node in isolated_set else 0,
                    graph["paths"].get(node, ""),
                )
                for node in nodes
            ],
        )
        conn.executemany(
            "INSERT INTO module_edges (snapshot_id, source, target) VALUES (?, ?, ?)",
            [(snapshot_id, source, target) for source, target in edges],
        )

    return latest_snapshot(conn)


def latest_snapshot(conn) -> dict:
    """Return the current snapshot with its modules and edges."""
    row = conn.execute(
        "SELECT * FROM graph_snapshots ORDER BY id DESC LIMIT 1"
    ).fetchone()
    if row is None:
        return {"snapshot": None, "modules": [], "edges": []}

    modules = [
        {
            "module": module["module"],
            "purpose": module["purpose"],
            "community": module["community"],
            "rank": module["rank"],
            "degree": module["degree"],
            "isolated": module["isolated"],
            "path": module["path"],
        }
        for module in conn.execute(
            """
            SELECT module, purpose, community, rank, degree, isolated, path
            FROM modules
            WHERE snapshot_id = ?
            ORDER BY isolated, rank DESC, module
            """,
            (row["id"],),
        ).fetchall()
    ]
    edges = [
        {"source": edge["source"], "target": edge["target"]}
        for edge in conn.execute(
            """
            SELECT source, target FROM module_edges
            WHERE snapshot_id = ?
            ORDER BY source, target
            """,
            (row["id"],),
        ).fetchall()
    ]

    return {
        "snapshot": {
            "id": row["id"],
            "generated_at": row["generated_at"],
            "source": row["source"],
            "node_count": row["node_count"],
            "edge_count": row["edge_count"],
            "isolated_count": row["isolated_count"],
            "receipt": row["receipt"],
        },
        "modules": modules,
        "edges": edges,
    }
