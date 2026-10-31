#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Unit tests for scripts/osp_board.py — cross-session task pool.

Seams (per Spec docs/specs/2026-10-23-lightweight-kanban.md): parse/render
round-trip, add, move + done-gate, list, CLI end-to-end. TDD: one slice per
seam, red before green. Zero-dependency: stdlib unittest only.
Run: python evals/test_osp_board.py
"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, SCRIPTS)

import osp_board  # noqa: E402


CANONICAL_TEXT = (
    "# Kanban — cross-session task pool\n"
    "\n"
    "> Machine-maintained by /osp-board; do not hand-edit statuses.\n"
    "> Statuses: backlog | doing | blocked | done. A done move is gated on its\n"
    "> Spec having every - [ ] criterion checked.\n"
    "\n"
    "| id | task | status | spec | updated | note |\n"
    "|---|---|---|---|---|---|\n"
    "| K1 | Build the board | doing | docs/specs/x.md | 2026-10-23T12:00 |  |\n"
    "| K2 | Pipe \\| escape | backlog |  |  |  |\n"
)


class ParseRenderTest(unittest.TestCase):
    """Seam 1: parse_kanban + render round-trip preserves canonical content."""

    def test_parse_rows(self):
        rows = osp_board.parse_kanban(CANONICAL_TEXT)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["id"], "K1")
        self.assertEqual(rows[0]["task"], "Build the board")
        self.assertEqual(rows[0]["status"], "doing")
        self.assertEqual(rows[0]["spec"], "docs/specs/x.md")
        self.assertEqual(rows[1]["task"], "Pipe | escape")  # \| unescaped
        self.assertEqual(rows[1]["spec"], "")

    def test_parse_empty_board(self):
        rows = osp_board.parse_kanban(osp_board.render([]))
        self.assertEqual(rows, [])

    def test_round_trip_byte_identical(self):
        self.assertEqual(osp_board.render(osp_board.parse_kanban(CANONICAL_TEXT)),
                         CANONICAL_TEXT)


class BoardDir(unittest.TestCase):
    """Temp project root for mutation tests."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="osp-board-")
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()


class AddTest(BoardDir):
    """Seam 2: add — backlog rows with auto-increment ids, honest refusals."""

    def test_add_appends_backlog_row_with_next_id(self):
        row, err = osp_board.add(self.root, "First task")
        self.assertIsNone(err)
        self.assertEqual(row["id"], "K1")
        self.assertEqual(row["status"], "backlog")
        self.assertNotEqual(row["updated"], "")
        row2, err2 = osp_board.add(self.root, "Second task", spec="docs/specs/s.md")
        self.assertIsNone(err2)
        self.assertEqual(row2["id"], "K2")
        self.assertEqual(row2["spec"], "docs/specs/s.md")
        self.assertEqual(len(osp_board.load(self.root)), 2)

    def test_add_refuses_empty_task(self):
        row, err = osp_board.add(self.root, "   ")
        self.assertIsNone(row)
        self.assertTrue(err)
        self.assertFalse(os.path.isfile(osp_board.board_path(self.root)))

    def test_add_refuses_multiline_task_and_spec_without_corrupting_rows(self):
        original, err = osp_board.add(self.root, "Existing task")
        self.assertIsNone(err)
        with open(osp_board.board_path(self.root), "rb") as f:
            before = f.read()
        forged_row = "| K99 | forged | doing | | | |"
        cases = (
            ("task", "Valid task\n" + forged_row, ""),
            ("spec", "Valid task", "docs/specs/x.md\r\n" + forged_row),
        )
        for field, task, spec in cases:
            with self.subTest(field=field):
                row, err = osp_board.add(self.root, task, spec=spec)
                self.assertIsNone(row)
                self.assertIn("multiline", err)
                with open(osp_board.board_path(self.root), "rb") as f:
                    self.assertEqual(f.read(), before)
        self.assertEqual(osp_board.load(self.root), [original])


class MoveGateTest(BoardDir):
    """Seam 3: move — done is hard-gated on the row's Spec criteria."""

    def _write_spec(self, name, text):
        path = os.path.join(self.root, "specs")
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, name), "w", encoding="utf-8") as f:
            f.write(text)
        return "specs/" + name

    def test_done_refused_on_unchecked_spec(self):
        spec = self._write_spec("open.md", "## Criteria\n\n- [x] one done\n- [ ] two pending\n")
        osp_board.add(self.root, "Gated task", spec=spec)
        row, err = osp_board.move(self.root, "K1", "done")
        self.assertIsNone(row)
        self.assertIn("REFUSED", err)
        self.assertIn("two pending", err)
        self.assertEqual(osp_board.load(self.root)[0]["status"], "backlog")  # no mutation

    def test_done_allowed_when_all_checked(self):
        spec = self._write_spec("closed.md", "## Criteria\n\n- [x] one\n- [x] two\n")
        osp_board.add(self.root, "Finished task", spec=spec)
        row, err = osp_board.move(self.root, "K1", "done")
        self.assertIsNone(err)
        self.assertEqual(row["status"], "done")

    def test_done_allowed_without_spec(self):
        osp_board.add(self.root, "No spec task")
        row, err = osp_board.move(self.root, "K1", "done")
        self.assertIsNone(err)
        self.assertEqual(row["status"], "done")

    def test_free_statuses(self):
        osp_board.add(self.root, "Roaming task")
        for status in ("doing", "blocked", "backlog"):
            row, err = osp_board.move(self.root, "K1", status)
            self.assertIsNone(err)
            self.assertEqual(row["status"], status)

    def test_unknown_id_and_status_refused(self):
        osp_board.add(self.root, "Only task")
        row, err = osp_board.move(self.root, "K9", "done")
        self.assertIsNone(row)
        self.assertIn("REFUSED", err)
        row2, err2 = osp_board.move(self.root, "K1", "bogus")
        self.assertIsNone(row2)
        self.assertIn("REFUSED", err2)
        self.assertEqual(osp_board.load(self.root)[0]["status"], "backlog")


class CliEndToEndTest(unittest.TestCase):
    """Seam 4+5: python scripts/osp_board.py — exit semantics and output."""

    def _run(self, root, *args):
        env = dict(os.environ)
        env["TRAE_PROJECT_DIR"] = root
        script = os.path.join(SCRIPTS, "osp_board.py")
        return subprocess.run([sys.executable, script, *args], cwd=root,
                              capture_output=True, env=env, timeout=60)

    def test_add_list_move_flow(self):
        root = tempfile.mkdtemp(prefix="osp-board-cli-")
        try:
            proc = self._run(root, "add", "Write docs", "--spec", "specs/s.md")
            self.assertEqual(proc.returncode, 0, proc.stdout)
            listing = self._run(root, "list")
            self.assertEqual(listing.returncode, 0)
            out = listing.stdout.decode("utf-8")
            self.assertIn("K1", out)
            self.assertIn("Write docs", out)
            self.assertIn("backlog 1", out)
            self.assertEqual(self._run(root, "move", "K1", "doing").returncode, 0)
            # spec file does not exist -> the gate refuses the done move
            refused = self._run(root, "move", "K1", "done")
            self.assertEqual(refused.returncode, 1)
            self.assertIn("REFUSED", refused.stdout.decode("utf-8"))
        finally:
            import shutil
            shutil.rmtree(root, ignore_errors=True)

    def test_list_empty_board(self):
        root = tempfile.mkdtemp(prefix="osp-board-cli-")
        try:
            proc = self._run(root, "list")
            self.assertEqual(proc.returncode, 0)
            self.assertIn("empty", proc.stdout.decode("utf-8"))
        finally:
            import shutil
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
