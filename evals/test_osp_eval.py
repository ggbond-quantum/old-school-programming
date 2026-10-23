#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Unit tests for scripts/osp_eval.py — module evaluation metrics.

Seams agreed 2026-10-23 (TDD): partition_metrics / directory_partition /
load_reference / mojo_distance / mojofm / CLI end-to-end. One slice per seam:
red -> green before the next. Zero-dependency: stdlib unittest only.
Run: python evals/test_osp_eval.py
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, SCRIPTS)

import osp_eval  # noqa: E402


class PartitionMetricsTest(unittest.TestCase):
    """Seam 1: MQ / TurboMQ / cluster factors for a given partition."""

    def test_two_clusters_hand_worked_mq(self):
        edges = [["a", "b"], ["b", "c"], ["c", "d"]]
        partition = {"a": "X", "b": "X", "c": "Y", "d": "Y"}

        result = osp_eval.partition_metrics(
            ["a", "b", "c", "d"], edges, partition)

        self.assertEqual(result["clusters"], 2)
        self.assertAlmostEqual(result["mq"], 4.0 / 3.0)
        x = result["cluster_factors"]["X"]
        self.assertEqual(x["size"], 2)
        self.assertEqual(x["mu"], 1)
        self.assertEqual(x["epsilon"], 1)
        self.assertAlmostEqual(x["cf"], 2.0 / 3.0)
        self.assertEqual(result["excluded_isolated"], 0)

    def test_turbomq_uses_weights_and_excludes_isolated(self):
        edges = [["a", "b"], ["a", "b"], ["b", "c"], ["c", "d"]]
        partition = {"a": "X", "b": "X", "c": "Y", "d": "Y", "e": "Y"}

        result = osp_eval.partition_metrics(
            ["a", "b", "c", "d", "e"], edges, partition)

        self.assertEqual(result["clusters"], 2)
        self.assertAlmostEqual(result["mq"], 4.0 / 3.0)
        self.assertAlmostEqual(result["turbomq"], 1.8 - 1.0 / 3.0)
        self.assertAlmostEqual(result["normalized_turbomq"],
                               (1.8 - 1.0 / 3.0) / 2)
        self.assertAlmostEqual(
            result["cluster_factors"]["X"]["cf_turbo"], 0.8)
        self.assertEqual(result["cluster_factors"]["Y"]["mu_turbo"], 1)
        self.assertEqual(result["cluster_factors"]["Y"]["epsilon_turbo"], 1)
        self.assertEqual(result["excluded_isolated"], 1)


class DirectoryPartitionTest(unittest.TestCase):
    """Seam 2: the directory layout as the fallback reference decomposition."""

    def test_module_paths_map_to_containing_directory(self):
        nodes = ["pkg/a", "pkg/sub/b", "rootmod", "pkg"]
        paths = {
            "pkg/a": "pkg/a.py",
            "pkg/sub/b": "pkg/sub/b.py",
            "rootmod": "rootmod.py",
            "pkg": "pkg/__init__.py",
        }

        result = osp_eval.directory_partition(nodes, paths)

        self.assertEqual(result, {
            "pkg/a": "pkg",
            "pkg": "pkg",
            "pkg/sub/b": "pkg/sub",
            "rootmod": ".",
        })


class LoadReferenceTest(unittest.TestCase):
    """Seam 3: JSON reference priority, strict validation, directory fallback."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="osp-eval-ref-")
        self.root = self._tmp.name
        os.makedirs(os.path.join(self.root, ".osp", "context"))
        self.nodes = ["pkg/a", "pkg/b"]
        self.paths = {"pkg/a": "pkg/a.py", "pkg/b": "pkg/b.py"}

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, payload):
        path = os.path.join(self.root, ".osp", "context", "reference.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(payload)

    def test_missing_json_falls_back_to_directory(self):
        partition, source, notes = osp_eval.load_reference(
            self.root, self.nodes, self.paths)

        self.assertEqual(partition, {"pkg/a": "pkg", "pkg/b": "pkg"})
        self.assertEqual(source, "directory")
        self.assertTrue(any("reference.json" in note for note in notes))

    def test_valid_json_takes_priority(self):
        self._write(
            '{"clusters": {"core": ["pkg/a"], "util": ["pkg/b"]}}')

        partition, source, notes = osp_eval.load_reference(
            self.root, self.nodes, self.paths)

        self.assertEqual(partition, {"pkg/a": "core", "pkg/b": "util"})
        self.assertEqual(source, "json")
        self.assertTrue(any("accepted" in note for note in notes))

    def test_invalid_json_falls_back_with_reason(self):
        cases = [
            ("not-json", "unreadable"),
            ('{"clusters": {"core": ["pkg/a", "pkg/a"], '
             '"util": ["pkg/b"]}}', "duplicate membership"),
            ('{"clusters": {"core": ["pkg/a"]}}', "missing evaluable nodes"),
            ('{"clusters": {"core": ["pkg/a", "ghost"], '
             '"util": ["pkg/b"]}}', "not an evaluable node"),
        ]
        for payload, needle in cases:
            with self.subTest(needle=needle):
                self._write(payload)

                partition, source, notes = osp_eval.load_reference(
                    self.root, self.nodes, self.paths)

                self.assertEqual(source, "directory")
                self.assertEqual(
                    partition,
                    osp_eval.directory_partition(self.nodes, self.paths))
                self.assertTrue(any(needle in note for note in notes),
                                f"{needle!r} not in {notes!r}")


class MojoDistanceTest(unittest.TestCase):
    """Seam 4: exact Move/Join distance (Wen & Tzerpos 2003)."""

    def test_hand_worked_example_needs_three_moves(self):
        source = {"1": "A1", "2": "A1", "3": "A1", "4": "A1",
                  "5": "A2", "6": "A2"}
        target = {"1": "B1", "2": "B1", "5": "B1",
                  "3": "B2", "4": "B2", "6": "B2"}

        self.assertEqual(osp_eval.mojo_distance(source, target), 3)

    def test_identical_partitions_need_no_operations(self):
        partition = {"a": "X", "b": "X", "c": "Y"}

        self.assertEqual(
            osp_eval.mojo_distance(partition, dict(partition)), 0)


class MojoFMTest(unittest.TestCase):
    """Seam 5: MoJoFM normalization and its degenerate denominator."""

    def test_hand_worked_score_is_twenty_five_percent(self):
        source = {"1": "A1", "2": "A1", "3": "A1", "4": "A1",
                  "5": "A2", "6": "A2"}
        target = {"1": "B1", "2": "B1", "5": "B1",
                  "3": "B2", "4": "B2", "6": "B2"}

        result = osp_eval.mojofm(source, target)

        self.assertEqual(result["mno"], 3)
        self.assertEqual(result["max_mno"], 4)
        self.assertAlmostEqual(result["score"], 25.0)

    def test_identical_partitions_score_100(self):
        partition = {"a": "X", "b": "X", "c": "Y"}

        result = osp_eval.mojofm(partition, dict(partition))

        self.assertAlmostEqual(result["score"], 100.0)
        self.assertEqual(result["mno"], 0)

    def test_all_singleton_reference_is_degenerate(self):
        target = {"a": "a", "b": "b"}
        identical = osp_eval.mojofm(dict(target), target)
        different = osp_eval.mojofm({"a": "X", "b": "X"}, target)

        self.assertEqual(identical["max_mno"], 0)
        self.assertAlmostEqual(identical["score"], 100.0)
        self.assertAlmostEqual(different["score"], 0.0)
        self.assertIn("degenerate", different["note"])


class CliTest(unittest.TestCase):
    """Seam 6: end-to-end report from a fixture project."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="osp-eval-cli-")
        self.root = self._tmp.name
        files = {
            "pkg/__init__.py": "",
            "pkg/a.py": "from pkg import b\n",
            "pkg/b.py": "",
            "pkg/iso.py": "x = 1\n",
        }
        for rel, content in files.items():
            path = os.path.join(self.root, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self):
        env = dict(os.environ)
        env["TRAE_PROJECT_DIR"] = self.root
        return subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "osp_eval.py")],
            cwd=self.root, env=env, capture_output=True, timeout=30,
        )

    def test_cli_writes_markdown_and_json(self):
        proc = self._run()

        self.assertEqual(proc.returncode, 0,
                         proc.stderr.decode("utf-8", "replace"))
        md_path = os.path.join(
            self.root, ".osp", "context", "metrics", "module-eval.md")
        json_path = os.path.join(
            self.root, ".osp", "context", "metrics", "module-eval.json")
        self.assertTrue(os.path.isfile(md_path))
        self.assertTrue(os.path.isfile(json_path))
        with open(md_path, encoding="utf-8") as f:
            markdown = f.read()
        self.assertIn("Honest boundary", markdown)
        self.assertIn("MoJoFM", markdown)
        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["status"], "ok")
        self.assertIn("recovered", data["partitions"])
        self.assertIn("reference", data["partitions"])
        self.assertIn("score", data["mojofm"])
        self.assertEqual(data["graph"]["isolated"], ["pkg", "pkg/iso"])

    def test_cli_interprets_low_mojofm_against_weaker_reference(self):
        """A 0% MoJoFM must not read as 'recovered is worse' when its MQ is higher."""
        with tempfile.TemporaryDirectory(prefix="osp-eval-interp-") as root:
            files = {
                "scripts/__init__.py": "",
                "scripts/a.py": "from scripts import b\n",
                "scripts/b.py": "",
                "evals/__init__.py": "",
                "evals/test_a.py": "from scripts import a\n",
                "evals/test_b.py": "from scripts import b\n",
            }
            for rel, content in files.items():
                path = os.path.join(root, *rel.split("/"))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)
            env = dict(os.environ)
            env["TRAE_PROJECT_DIR"] = root
            proc = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS, "osp_eval.py")],
                cwd=root, env=env, capture_output=True, timeout=30,
            )
            self.assertEqual(proc.returncode, 0,
                             proc.stderr.decode("utf-8", "replace"))
            md_path = os.path.join(
                root, ".osp", "context", "metrics", "module-eval.md")
            json_path = os.path.join(
                root, ".osp", "context", "metrics", "module-eval.json")
            with open(md_path, encoding="utf-8") as f:
                markdown = f.read()
            with open(json_path, encoding="utf-8") as f:
                data = json.load(f)
            self.assertTrue(data["graph"]["unit_weights"])
            self.assertIn("TurboMQ equals MQ", markdown)
            self.assertIn("scores higher than the reference", markdown)

    def test_cli_empty_project_is_no_signal(self):
        with tempfile.TemporaryDirectory(prefix="osp-eval-empty-") as root:
            env = dict(os.environ)
            env["TRAE_PROJECT_DIR"] = root
            proc = subprocess.run(
                [sys.executable, os.path.join(SCRIPTS, "osp_eval.py")],
                cwd=root, env=env, capture_output=True, timeout=30,
            )

            self.assertEqual(proc.returncode, 0,
                             proc.stderr.decode("utf-8", "replace"))
            md_path = os.path.join(
                root, ".osp", "context", "metrics", "module-eval.md")
            json_path = os.path.join(
                root, ".osp", "context", "metrics", "module-eval.json")
            with open(md_path, encoding="utf-8") as f:
                markdown = f.read()
            with open(json_path, encoding="utf-8") as f:
                data = json.load(f)
            self.assertIn("No import edges found", markdown)
            self.assertEqual(data["status"], "no_signal")


if __name__ == "__main__":
    unittest.main()
