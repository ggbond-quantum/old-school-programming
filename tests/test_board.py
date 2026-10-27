"""Kanban board API over .osp/kanban.md (M4)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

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
