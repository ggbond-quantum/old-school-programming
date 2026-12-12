"""Direct tests for scripts/osp_board.py: concurrency and atomic saves."""

import subprocess
import sys
import threading
from pathlib import Path

import pytest

from scripts import osp_board


def test_concurrent_process_adds_keep_every_row_with_unique_ids(tmp_path):
    gate = tmp_path / "gate"
    gate.mkdir()
    root = tmp_path / "project"
    root.mkdir()
    count = 6
    worker = """
import os
import sys
import time
from scripts import osp_board

root, task, gate, count = sys.argv[1:]
real_load = osp_board.load

def rendezvous_load(root):
    with open(os.path.join(gate, task), "x"):
        pass
    deadline = time.monotonic() + 3
    while len(os.listdir(gate)) < int(count) and time.monotonic() < deadline:
        time.sleep(0.01)
    return real_load(root)

osp_board.load = rendezvous_load
os.environ["TRAE_PROJECT_DIR"] = root
sys.argv = ["osp_board.py", "add", task]
osp_board.main()
"""
    processes = [
        subprocess.Popen(
            [
                sys.executable,
                "-c",
                worker,
                str(root),
                f"task-{number}",
                str(gate),
                str(count),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        for number in range(count)
    ]
    results = [process.communicate(timeout=15) for process in processes]

    assert [process.returncode for process in processes] == [0] * count, results
    rows = osp_board.load(root)
    assert {row["task"] for row in rows} == {f"task-{n}" for n in range(count)}
    ids = [row["id"] for row in rows]
    assert len(ids) == count
    assert len(set(ids)) == count
    assert sorted(ids, key=lambda id_: int(id_[1:])) == [f"K{n}" for n in range(1, count + 1)]


def test_add_and_move_do_not_lose_each_others_updates(tmp_path, monkeypatch):
    row, error = osp_board.add(tmp_path, "Original")
    assert error is None
    real_load = osp_board.load
    rendezvous = threading.Barrier(2)
    outcomes = []

    def rendezvous_load(root):
        try:
            rendezvous.wait(timeout=1)
        except threading.BrokenBarrierError:
            pass
        return real_load(root)

    def mutate(operation):
        outcomes.append(operation())

    monkeypatch.setattr(osp_board, "load", rendezvous_load)
    mover = threading.Thread(target=mutate, args=(lambda: osp_board.move(tmp_path, "K1", "blocked"),))
    adder = threading.Thread(target=mutate, args=(lambda: osp_board.add(tmp_path, "Added"),))
    mover.start()
    adder.start()
    mover.join(5)
    adder.join(5)

    assert not mover.is_alive()
    assert not adder.is_alive()
    assert [error for _, error in outcomes] == [None, None]
    rows = osp_board.load(tmp_path)
    assert {row["task"] for row in rows} == {"Original", "Added"}
    assert rows[0]["status"] == "blocked"


def test_save_atomically_replaces_and_preserves_original_on_failure(
    tmp_path, monkeypatch
):
    osp_board.save(tmp_path, [{"id": "K1", "task": "Original"}])
    path = Path(osp_board.board_path(tmp_path))
    original = path.read_bytes()
    replacements = []

    def fail_replace(source, target):
        source = Path(source)
        assert source.parent == path.parent
        assert source != path
        assert Path(target) == path
        replacements.append(source)
        assert b"Replacement" in source.read_bytes()
        raise OSError("simulated replace failure")

    monkeypatch.setattr(osp_board.os, "replace", fail_replace)
    with pytest.raises(OSError, match="simulated replace failure"):
        osp_board.save(tmp_path, [{"id": "K1", "task": "Replacement"}])

    assert len(replacements) == 1
    assert path.read_bytes() == original
    assert not replacements[0].exists()


def test_legacy_board_migrates_to_eight_columns(tmp_path):
    board = tmp_path / ".osp" / "kanban.md"
    board.parent.mkdir(parents=True)
    board.write_text(
        "# Kanban\n\n"
        "| id | task | status | spec | updated | note |\n"
        "|---|---|---|---|---|---|\n"
        "| K1 | Legacy task | done | docs/specs/old.md | 2026-01-01T00:00:00 |  |\n",
        encoding="utf-8",
    )
    rows = osp_board.load(tmp_path)
    assert rows[0]["type"] == "legacy"
    assert rows[0]["primary_doc"] == "docs/specs/old.md"
    assert rows[0]["parent"] == ""
    osp_board.migrate(tmp_path)
    text = board.read_text(encoding="utf-8")
    assert "| id | task | type | status | primary_doc | updated | note | parent |" in text
    assert "| K1 | Legacy task | legacy | done | docs/specs/old.md |" in text


def test_pre_parent_seven_column_board_parses_with_empty_parent(tmp_path):
    board = tmp_path / ".osp" / "kanban.md"
    board.parent.mkdir(parents=True)
    board.write_text(
        "# Kanban\n\n"
        "| id | task | type | status | primary_doc | updated | note |\n"
        "|---|---|---|---|---|---|---|\n"
        "| K1 | Old new | feature | doing | docs/specs/old.md | 2026-01-01T00:00:00 |  |\n",
        encoding="utf-8",
    )
    rows = osp_board.load(tmp_path)
    assert rows[0]["parent"] == ""
    assert rows[0]["type"] == "feature"
    osp_board.migrate(tmp_path)
    assert "| id | task | type | status | primary_doc | updated | note | parent |" in board.read_text(
        encoding="utf-8"
    )


def test_add_supports_type_and_primary_doc(tmp_path):
    row, error = osp_board.add(tmp_path, "Fix", "docs/specs/fix.md", "bug")
    assert error is None
    assert row["type"] == "bug"
    assert row["primary_doc"] == "docs/specs/fix.md"
    assert row["status"] == "backlog"


def test_add_supports_mvp_type(tmp_path):
    row, error = osp_board.add(tmp_path, "MVP", "docs/specs/mvp.md", "mvp")
    assert error is None
    assert row["type"] == "mvp"


def test_add_refuses_retired_refactor_type(tmp_path):
    row, error = osp_board.add(
        tmp_path, "Refactor", "docs/specs/refactor.md", "refactor")
    assert row is None
    assert error and "unknown type 'refactor'" in error


def test_unknown_type_refusal_lists_every_workflow_type(tmp_path):
    _, error = osp_board.add(tmp_path, "Nope", "", "nope")
    expected = ("feature | bug | experiment | architecture | "
                "algorithm | mvp")
    assert error and expected in error


def test_done_gate_for_mvp_checks_spec_items(tmp_path):
    doc = tmp_path / "docs" / "specs" / "mvp.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("- [ ] demo path\n", encoding="utf-8")
    osp_board.add(tmp_path, "MVP", "docs/specs/mvp.md", "mvp")
    _, error = osp_board.move(tmp_path, "K1", "done")
    assert error and "unchecked" in error
    doc.write_text("- [x] demo path\n", encoding="utf-8")
    row, error = osp_board.move(tmp_path, "K1", "done")
    assert error is None
    assert row["status"] == "done"


def test_parked_status_is_accepted(tmp_path):
    osp_board.add(tmp_path, "Park me")
    row, error = osp_board.move(tmp_path, "K1", "parked")
    assert error is None
    assert row["status"] == "parked"


def test_done_gate_refuses_a_row_without_a_primary_document(tmp_path):
    row, error = osp_board.add(tmp_path, "No doc")
    assert error is None

    _, error = osp_board.move(tmp_path, row["id"], "done")
    assert error and "no primary document" in error
    assert osp_board.load(tmp_path)[0]["status"] == "backlog"


def test_legacy_row_without_a_primary_document_still_moves_to_done(tmp_path):
    osp_board.save(tmp_path, [{
        "id": "K1", "task": "Old", "type": "legacy", "status": "backlog",
        "primary_doc": "", "updated": "2026-01-01", "note": "", "parent": "",
    }])

    row, error = osp_board.move(tmp_path, "K1", "done")
    assert error is None
    assert row["status"] == "done"


def test_done_gate_for_architecture_requires_an_accepted_doc(tmp_path):
    doc = tmp_path / "docs" / "adr" / "x.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("---\nstatus: proposed\n---\n\n# ADR\n", encoding="utf-8")
    osp_board.add(tmp_path, "ADR", "docs/adr/x.md", "architecture")
    _, error = osp_board.move(tmp_path, "K1", "done")
    assert error and "not accepted" in error
    doc.write_text("---\nstatus: accepted\n---\n\n# ADR\n", encoding="utf-8")
    row, error = osp_board.move(tmp_path, "K1", "done")
    assert error is None
    assert row["status"] == "done"


def test_done_gate_for_feature_checks_unchecked_spec_items(tmp_path):
    doc = tmp_path / "docs" / "specs" / "x.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("- [ ] still open\n", encoding="utf-8")
    osp_board.add(tmp_path, "Feature", "docs/specs/x.md", "feature")
    _, error = osp_board.move(tmp_path, "K1", "done")
    assert error and "unchecked" in error
    doc.write_text("- [x] done\n", encoding="utf-8")
    row, error = osp_board.move(tmp_path, "K1", "done")
    assert error is None
    assert row["status"] == "done"


def test_done_gate_for_algorithm_requires_an_accepted_note(tmp_path):
    doc = tmp_path / "docs" / "algorithms" / "x.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("---\nstatus: draft\n---\n\n# Note\n", encoding="utf-8")
    osp_board.add(tmp_path, "Algorithm", "docs/algorithms/x.md", "algorithm")
    _, error = osp_board.move(tmp_path, "K1", "done")
    assert error and "not accepted" in error
    doc.write_text("---\nstatus: accepted\n---\n\n# Note\n", encoding="utf-8")
    row, error = osp_board.move(tmp_path, "K1", "done")
    assert error is None
    assert row["status"] == "done"


def test_done_gate_for_experiment_checks_spec_items(tmp_path):
    doc = tmp_path / "docs" / "specs" / "experiment.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("- [ ] run and measure\n", encoding="utf-8")
    osp_board.add(tmp_path, "Experiment", "docs/specs/experiment.md",
                  "experiment")
    _, error = osp_board.move(tmp_path, "K1", "done")
    assert error and "unchecked" in error
    doc.write_text("- [x] run and measure\n", encoding="utf-8")
    row, error = osp_board.move(tmp_path, "K1", "done")
    assert error is None
    assert row["status"] == "done"


def test_add_supports_parent_and_rejects_orphans(tmp_path):
    parent, error = osp_board.add(tmp_path, "Parent")
    assert error is None
    child, error = osp_board.add(tmp_path, "Child", parent=parent["id"])
    assert error is None
    assert child["parent"] == "K1"

    _, error = osp_board.add(tmp_path, "Orphan", parent="K99")
    assert error and "not on the board" in error
    _, error = osp_board.add(tmp_path, "Bad", parent="nope")
    assert error and "must look like" in error


def test_parent_done_requires_children_done(tmp_path):
    docs = tmp_path / "docs" / "specs"
    docs.mkdir(parents=True)
    (docs / "parent.md").write_text("- [x] done\n", encoding="utf-8")
    (docs / "child.md").write_text("- [x] done\n", encoding="utf-8")
    parent, _ = osp_board.add(tmp_path, "Parent", "docs/specs/parent.md", "feature")
    child, _ = osp_board.add(
        tmp_path, "Child", "docs/specs/child.md", "feature", parent["id"]
    )

    _, error = osp_board.move(tmp_path, parent["id"], "done")
    assert error and "unfinished child" in error
    _, error = osp_board.move(tmp_path, child["id"], "done")
    assert error is None
    row, error = osp_board.move(tmp_path, parent["id"], "done")
    assert error is None
    assert row["status"] == "done"
