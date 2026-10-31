"""Kanban board API over .osp/kanban.md (M4)."""

import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from scripts import osp_board
from server.app import create_app

ROLES = Path(__file__).resolve().parents[1] / "roles"

BOARD_TEXT = """# Kanban — cross-session task pool

| id | task | status | spec | updated | note |
|---|---|---|---|---|---|
| K1 | Wire the board | doing | docs/specs/gated.md | 2026-10-28T10:00:00 | |
| K2 | Old task | done | | 2026-10-28T09:00:00 | shipped |
"""


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=tmp_path)
    with TestClient(app) as test_client:
        yield test_client


def write_board(root):
    path = root / ".osp" / "kanban.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(BOARD_TEXT, encoding="utf-8")
    return path


def write_spec(root, text):
    path = root / "docs" / "specs" / "gated.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_read_board_returns_rows_and_counts(client, tmp_path):
    write_board(tmp_path)

    response = client.get("/api/board")

    assert response.status_code == 200, response.text
    payload = response.json()
    assert [row["id"] for row in payload["rows"]] == ["K1", "K2"]
    assert payload["rows"][0] == {
        "id": "K1",
        "task": "Wire the board",
        "status": "doing",
        "spec": "docs/specs/gated.md",
        "updated": "2026-10-28T10:00:00",
        "note": "",
    }
    assert payload["counts"] == {
        "backlog": 0,
        "doing": 1,
        "blocked": 0,
        "done": 1,
    }


def test_missing_board_file_is_an_empty_board(client):
    response = client.get("/api/board")

    assert response.status_code == 200
    assert response.json() == {
        "rows": [],
        "counts": {"backlog": 0, "doing": 0, "blocked": 0, "done": 0},
    }


def test_add_task_appends_a_backlog_row(client, tmp_path):
    write_board(tmp_path)

    response = client.post(
        "/api/board/tasks", json={"task": "New task", "spec": "docs/specs/x.md"}
    )

    assert response.status_code == 201, response.text
    row = response.json()
    assert row["id"] == "K3"
    assert row["task"] == "New task"
    assert row["status"] == "backlog"
    assert row["spec"] == "docs/specs/x.md"
    assert row["updated"]
    assert "K3" in (tmp_path / ".osp" / "kanban.md").read_text(encoding="utf-8")


def test_add_empty_task_is_400_and_leaves_the_file_alone(client, tmp_path):
    path = write_board(tmp_path)
    before = path.read_bytes()

    response = client.post("/api/board/tasks", json={"task": "   "})

    assert response.status_code == 400
    assert response.json()["detail"].startswith("REFUSED: empty task text")
    assert path.read_bytes() == before


def test_move_task_updates_status(client, tmp_path):
    write_board(tmp_path)

    response = client.post("/api/board/tasks/K1/move", json={"status": "blocked"})

    assert response.status_code == 200, response.text
    row = response.json()
    assert row["id"] == "K1"
    assert row["status"] == "blocked"
    assert any(
        line.startswith("| K1 |") and " blocked " in line
        for line in (tmp_path / ".osp" / "kanban.md").read_text(encoding="utf-8").splitlines()
    )


def test_move_unknown_status_is_400(client, tmp_path):
    write_board(tmp_path)

    response = client.post("/api/board/tasks/K1/move", json={"status": "later"})

    assert response.status_code == 400


def test_move_unknown_id_is_404(client, tmp_path):
    write_board(tmp_path)

    response = client.post("/api/board/tasks/K99/move", json={"status": "doing"})

    assert response.status_code == 404


def test_done_move_with_unchecked_criteria_is_409_and_unchanged(client, tmp_path):
    path = write_board(tmp_path)
    write_spec(tmp_path, "- [x] finished\n- [ ] still open\n")
    before = path.read_bytes()

    response = client.post("/api/board/tasks/K1/move", json={"status": "done"})

    assert response.status_code == 409
    detail = response.json()["detail"]
    assert "REFUSED:" in detail
    assert "still open" in detail
    assert path.read_bytes() == before


def test_done_move_with_every_criterion_checked_succeeds(client, tmp_path):
    write_board(tmp_path)
    write_spec(tmp_path, "- [x] finished\n")

    response = client.post("/api/board/tasks/K1/move", json={"status": "done"})

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "done"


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
