#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Unit tests for scripts/osp_graph.py — import-graph decomposition pipeline.

Seams agreed 2026-10-23 (TDD): extract_imports / louvain / pagerank / render /
CLI end-to-end. One slice per seam: red -> green before the next.
Zero-dependency: stdlib unittest only. Run: python evals/test_osp_graph.py
"""

import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, SCRIPTS)

import osp_graph  # noqa: E402


class ProjectFixture:
    """Create a throwaway project from {relative_path: content}."""

    def __init__(self, files):
        self._tmp = tempfile.TemporaryDirectory(prefix="osp-graph-")
        self.root = self._tmp.name
        for rel, content in files.items():
            p = os.path.join(self.root, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)

    def close(self):
        self._tmp.cleanup()


class ExtractImportsTest(unittest.TestCase):
    """Seam 1: local/external/relative import resolution at file level."""

    def setUp(self):
        self.fx = ProjectFixture({
            "pkg/__init__.py": "",
            "pkg/a.py": "from pkg import b\nimport os\n",
            "pkg/b.py": "import json\n",
            "pkg/c.py": "from . import b\nfrom .a import foo\n",
            "x.py": "from pkg.a import something\n",
            "pkg/bad.py": "def broken(:\n",
        })
        self.result = osp_graph.extract_imports(self.fx.root)

    def tearDown(self):
        self.fx.close()

    def test_local_edges_resolved(self):
        edges = {tuple(e) for e in self.result["edges"]}
        self.assertIn(("pkg/a", "pkg/b"), edges)   # from pkg import b -> submodule
        self.assertIn(("pkg/c", "pkg/b"), edges)   # from . import b
        self.assertIn(("pkg/c", "pkg/a"), edges)   # from .a import foo
        self.assertIn(("x", "pkg/a"), edges)       # from pkg.a import something

    def test_externals_recorded_never_edges(self):
        self.assertIn("os", self.result["externals"]["pkg/a"])
        self.assertIn("json", self.result["externals"]["pkg/b"])
        self.assertNotIn("os", self.result["nodes"])
        for src, dst in self.result["edges"]:
            self.assertIn(src, self.result["nodes"])
            self.assertIn(dst, self.result["nodes"])

    def test_broken_file_counted_but_listed(self):
        self.assertIn("pkg/bad", self.result["nodes"])
        self.assertEqual(self.result["skipped_files"], 1)

    def test_return_keys_are_documented(self):
        """J1: the extract_imports docstring must describe every returned key."""
        doc = osp_graph.extract_imports.__doc__
        for key in ("nodes", "edges", "externals", "purposes", "paths",
                    "skipped_files"):
            self.assertIn(key, doc)

    def test_bare_name_resolved_by_unique_basename(self):
        """sys.path-style bare imports resolve when the basename is unique."""
        fx = ProjectFixture({
            "scripts/tool.py": "x = 1\n",
            "app/main.py": "import tool\n",
        })
        try:
            result = osp_graph.extract_imports(fx.root)
            edges = {tuple(e) for e in result["edges"]}
            self.assertIn(("app/main", "scripts/tool"), edges)
            self.assertEqual(result["externals"]["app/main"], [])
        finally:
            fx.close()


    def test_nested_static_imports_exclude_dynamic_imports(self):
        fx = ProjectFixture({
            "pkg/__init__.py": "",
            "pkg/a.py": (
                "def load():\n"
                "    import pkg.b\n"
                "    from pkg import c\n"
                "    import importlib\n"
                "    importlib.import_module('pkg.d')\n"
                "    return __import__('pkg.e')\n"
            ),
            "pkg/b.py": "",
            "pkg/c.py": "",
            "pkg/d.py": "",
            "pkg/e.py": "",
        })
        try:
            result = osp_graph.extract_imports(fx.root)
            self.assertEqual(result["edges"], [
                ["pkg/a", "pkg/b"],
                ["pkg/a", "pkg/c"],
            ])
        finally:
            fx.close()


    def test_module_purpose_from_docstring(self):
        """The user's dsh note: outputs must say what each module IS."""
        fx = ProjectFixture({
            "a.py": '"""Adds numbers together.\nLonger story follows.\n"""\nimport os\n',
            "b.py": "import os\n",
        })
        try:
            result = osp_graph.extract_imports(fx.root)
            self.assertEqual(result["purposes"]["a"], "Adds numbers together.")
            self.assertEqual(result["purposes"]["b"], "(no docstring)")
        finally:
            fx.close()

    def test_agent_and_ci_dirs_skipped(self):
        """Plugin/agent/CI config dirs are not product code (dsh noise finding)."""
        fx = ProjectFixture({
            ".trae/scripts/osp_hook.py": "import os\n",
            ".claude/tool.py": "x = 1\n",
            ".agents/skill.py": "x = 1\n",
            ".github/tools/check.py": "import json\n",
            "app.py": "import os\n",
        })
        try:
            result = osp_graph.extract_imports(fx.root)
            self.assertEqual(result["nodes"], ["app"])
        finally:
            fx.close()

    def test_src_layout_package_resolves(self):
        """src-layout packages are importable by their runtime dotted names
        (hatch/uv style) — the office->_resources miss found in dsh."""
        fx = ProjectFixture({
            "python/sdk-runtime/src/myrt/__init__.py": "",
            "python/sdk-runtime/src/myrt/_res.py": "x = 1\n",
            "app/office.py": "import myrt\n"
                             "from myrt._res import run_office_process\n",
        })
        try:
            result = osp_graph.extract_imports(fx.root)
            edges = {tuple(e) for e in result["edges"]}
            self.assertIn(("app/office", "python/sdk-runtime/src/myrt"), edges)
            self.assertIn(("app/office", "python/sdk-runtime/src/myrt/_res"), edges)
            self.assertEqual(result["externals"]["app/office"], [])
            # src-aliases must not duplicate the node list (dsh regression:
            # hub list printed the same node twice)
            self.assertEqual(result["nodes"],
                             ["app/office", "python/sdk-runtime/src/myrt",
                              "python/sdk-runtime/src/myrt/_res"])
        finally:
            fx.close()


class LouvainTest(unittest.TestCase):
    """Seam 2: Louvain communities — planted partitions, determinism.

    Expected values are independent worked examples: a bridge cannot merge
    two triangles; a star's optimal partition is the single community.
    (A bare clique is deliberately NOT asserted: modularity's resolution
    limit makes its optimal split ambiguous.)
    """

    TRIANGLES_BRIDGE = [
        ("a", "b"), ("b", "a"), ("a", "c"), ("c", "a"), ("b", "c"), ("c", "b"),
        ("d", "e"), ("e", "d"), ("d", "f"), ("f", "d"), ("e", "f"), ("f", "e"),
        ("c", "d"), ("d", "c"),
    ]

    STAR = [("hub", "l1"), ("l1", "hub"), ("hub", "l2"), ("l2", "hub"),
            ("hub", "l3"), ("l3", "hub")]

    def test_planted_partition_recovered(self):
        part = osp_graph.louvain(self.TRIANGLES_BRIDGE)
        self.assertEqual(part["a"], part["b"])
        self.assertEqual(part["a"], part["c"])
        self.assertEqual(part["d"], part["e"])
        self.assertEqual(part["d"], part["f"])
        self.assertNotEqual(part["a"], part["d"])
        self.assertEqual(len(set(part.values())), 2)

    def test_star_is_one_community(self):
        part = osp_graph.louvain(self.STAR)
        self.assertEqual(len(set(part.values())), 1)

    def test_deterministic(self):
        self.assertEqual(osp_graph.louvain(self.TRIANGLES_BRIDGE),
                         osp_graph.louvain(self.TRIANGLES_BRIDGE))

    def test_empty_edges(self):
        self.assertEqual(osp_graph.louvain([]), {})


class PageRankTest(unittest.TestCase):
    """Seam 3: PageRank — properties from the definition, not re-computation."""

    def test_symmetric_pair_uniform(self):
        ranks = osp_graph.pagerank([("a", "b"), ("b", "a")])
        self.assertAlmostEqual(ranks["a"], ranks["b"], places=6)
        self.assertAlmostEqual(sum(ranks.values()), 1.0, places=6)

    def test_in_hub_strictly_highest(self):
        # worked example: three leaves vote for the hub; hub votes for l1
        ranks = osp_graph.pagerank([("l1", "hub"), ("l2", "hub"),
                                    ("l3", "hub"), ("hub", "l1")])
        self.assertEqual(max(ranks, key=ranks.get), "hub")
        self.assertAlmostEqual(sum(ranks.values()), 1.0, places=6)

    def test_dangling_mass_redistributed(self):
        ranks = osp_graph.pagerank([("a", "b")])  # b has no out-links
        self.assertAlmostEqual(sum(ranks.values()), 1.0, places=6)
        self.assertGreater(ranks["b"], ranks["a"])

    def test_empty_edges(self):
        self.assertEqual(osp_graph.pagerank([]), {})


class RenderTest(unittest.TestCase):
    """Seam 4: mermaid + DOT emission — clusters, hub selection, quoting."""

    def setUp(self):
        self.nodes = ["a (2)", "b", "c", "d"]
        self.edges = [["a (2)", "b"], ["c", "a (2)"], ["d", "b"]]
        self.comm = {"a (2)": 0, "b": 0, "c": 1, "d": 1}
        self.ranks = {"a (2)": 0.5, "b": 0.2, "c": 0.2, "d": 0.1}
        self.out = osp_graph.render(self.nodes, self.edges, self.comm, self.ranks)

    def test_hubs_selected_from_top_ranks(self):
        self.assertEqual(self.out["hubs"][0], "a (2)")
        self.assertNotIn("d", self.out["hubs"])

    def test_zero_rank_nodes_are_not_hubs(self):
        """Dogfood finding: sparse graphs leave most ranks at 0 — listing
        zero-centrality nodes as "hubs" would be misleading."""
        out = osp_graph.render(self.nodes, self.edges, self.comm,
                               {"a (2)": 0.5, "b": 0.0, "c": 0.0, "d": 0.0})
        self.assertEqual(out["hubs"], ["a (2)"])

    def test_mermaid_clusters_quoting_and_highlight(self):
        m = self.out["mermaid"]
        self.assertIn("subgraph", m)
        self.assertIn('"a (2)"', m)   # paren label double-quoted (osp_init lesson)
        self.assertIn("-->", m)
        self.assertIn("classDef", m)   # hub highlight machinery present

    def test_dot_clusters_and_quoting(self):
        d = self.out["dot"]
        self.assertIn("subgraph cluster", d)
        self.assertIn('"a (2)"', d)
        self.assertIn("->", d)


class SplitNodesTest(unittest.TestCase):
    """J2: one shared definition of edge nodes vs isolated nodes."""

    def test_splits_edge_nodes_from_isolated(self):
        nodes = ["a", "b", "c", "d"]
        edges = [["a", "b"], ["b", "c"]]

        edge_nodes, isolated = osp_graph.split_nodes(nodes, edges)

        self.assertEqual(sorted(edge_nodes), ["a", "b", "c"])
        self.assertEqual(isolated, ["d"])


class CliEndToEndTest(unittest.TestCase):
    """Seam 5: python scripts/osp_graph.py — outputs written, always exit 0."""

    def _run(self, root):
        env = dict(os.environ)
        env["TRAE_PROJECT_DIR"] = root
        script = os.path.join(SCRIPTS, "osp_graph.py")
        return subprocess.run([sys.executable, script], cwd=root,
                              capture_output=True, env=env, timeout=60)

    def test_writes_outputs_and_exits_zero(self):
        fx = ProjectFixture({
            "pkg/__init__.py": "",
            "pkg/a.py": '"""Add todos to the store."""\nfrom pkg import b\n',
            "pkg/b.py": "import json\n",
        })
        try:
            proc = self._run(fx.root)
            self.assertEqual(proc.returncode, 0)
            graphs = os.path.join(fx.root, ".osp", "context", "graphs")
            with open(os.path.join(graphs, "imports.md"), encoding="utf-8") as f:
                md = f.read()
            with open(os.path.join(graphs, "imports.dot"), encoding="utf-8") as f:
                dot = f.read()
            self.assertIn("import-level", md)   # honest boundary stated
            self.assertIn("pkg/a", md)
            self.assertIn("digraph", dot)
            self.assertIn("## Module purposes", md)          # E1: purposes section
            self.assertIn("Add todos to the store.", md)    # docstring surfaced
        finally:
            fx.close()

    def test_isolated_nodes_listed_separately(self):
        """dsh finding: zero-edge nodes must not pollute a real cluster —
        they get their own md section instead."""
        fx = ProjectFixture({
            "pkg/__init__.py": "",
            "pkg/a.py": "from pkg import b\n",
            "pkg/b.py": "import json\n",
            "lonely.py": "import os\n",
        })
        try:
            proc = self._run(fx.root)
            self.assertEqual(proc.returncode, 0)
            with open(os.path.join(fx.root, ".osp", "context", "graphs", "imports.md"),
                      encoding="utf-8") as f:
                md = f.read()
            self.assertIn("## Isolated (no local imports)", md)
            self.assertIn("`lonely`", md)
        finally:
            fx.close()

    def test_empty_project_degrades(self):
        fx = ProjectFixture({"notes.txt": "hello"})
        try:
            proc = self._run(fx.root)
            self.assertEqual(proc.returncode, 0)
            with open(os.path.join(fx.root, ".osp", "context", "graphs", "imports.md"),
                      encoding="utf-8") as f:
                md = f.read()
            self.assertIn("no importable Python files", md)
        finally:
            fx.close()


class RegenHintTest(unittest.TestCase):
    """ARMED-round real task: the Regenerate hint must name the script's own
    location relative to the project root (foreign deployments live under
    .trae/scripts — the old hardcoded hint was wrong there)."""

    def test_hint_names_the_running_script_relative_to_root(self):
        here = os.path.dirname(os.path.abspath(osp_graph.__file__))
        root = os.path.dirname(here)
        self.assertEqual(osp_graph.regen_hint(root), "python scripts/osp_graph.py")
        # a foreign root (the parent dir) yields the deeper relative path
        self.assertEqual(osp_graph.regen_hint(os.path.dirname(root)),
                         "python old-school-programming/scripts/osp_graph.py")

    def test_hint_shell_quotes_script_paths_containing_spaces(self):
        root = os.path.join(tempfile.gettempdir(), "repo with spaces")
        script = os.path.join(root, "script dir", "osp_graph.py")
        with mock.patch.object(osp_graph, "__file__", script):
            self.assertEqual(osp_graph.regen_hint(root),
                             "python 'script dir/osp_graph.py'")


if __name__ == "__main__":
    unittest.main(verbosity=2)
