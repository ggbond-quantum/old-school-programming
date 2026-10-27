"""Work log tests: database row plus JSONL ledger (Slice E)."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "roles"


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=tmp_path)
    with TestClient(app) as test_client:
        yield test_client


def post_log(client, **overrides):
    payload = {
        "role_id": "architect",
        "summary": "Wrote the architecture spine",
        "files": ["docs/trd/x/architecture.md"],
        "commit_hash": "abc123",
        "run_id": None,
    }
    payload.update(overrides)
    return client.post("/api/worklogs", json=payload)


def test_creates_row_and_jsonl_line(client, tmp_path):
    response = post_log(client)

    assert response.status_code == 201
    body = response.json()
    assert body["role_id"] == "architect"
    assert body["summary"] == "Wrote the architecture spine"

    ledger = tmp_path / ".osp" / "roles" / "architect" / "worklog.jsonl"
    assert ledger.is_file()
    lines = ledger.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert list(record) == ["date", "summary", "files", "commit_hash", "run_id"]
    assert record["commit_hash"] == "abc123"


def test_lists_by_role(client):
    post_log(client, summary="first")
    post_log(client, summary="second")

    response = client.get("/api/worklogs", params={"role_id": "architect"})

    assert response.status_code == 200
    summaries = [log["summary"] for log in response.json()]
    assert summaries == ["second", "first"]


def test_survives_a_restart(tmp_path):
    db_file = tmp_path / "roles.db"
    first = create_app(db_path=db_file, roles_dir=ROLES, root=tmp_path)
    with TestClient(first) as client:
        post_log(client, summary="durable")

    second = create_app(db_path=db_file, roles_dir=ROLES, root=tmp_path)
    with TestClient(second) as client:
        logs = client.get("/api/worklogs", params={"role_id": "architect"}).json()

    assert [log["summary"] for log in logs] == ["durable"]


def test_unknown_role_is_rejected(client):
    response = post_log(client, role_id="ghost")

    assert response.status_code == 404


def test_missing_summary_is_rejected(client):
    response = client.post("/api/worklogs", json={"role_id": "architect"})

    assert response.status_code == 422
