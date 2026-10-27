"""Workflow run lifecycle API (M3)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app

ROLES = Path(__file__).resolve().parents[1] / "roles"


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=tmp_path)
    with TestClient(app) as test_client:
        yield test_client


def test_create_run_is_running(client):
    response = client.post(
        "/api/runs",
        json={"task": "Ship M3", "roles": ["dev", "engineer"], "server_started": True},
    )

    assert response.status_code == 201, response.text
    run = response.json()
    assert run["status"] == "running"
    assert run["roles"] == ["dev", "engineer"]
    assert run["server_started"] is True
    assert run["started_at"]
    assert run["ended_at"] is None


def test_list_runs_is_newest_first(client):
    first = client.post("/api/runs", json={"task": "one", "roles": ["dev"]}).json()
    second = client.post("/api/runs", json={"task": "two", "roles": ["pm"]}).json()

    runs = client.get("/api/runs").json()

    assert [run["id"] for run in runs] == [second["id"], first["id"]]


def test_close_run_stores_terminal_status(client):
    run = client.post("/api/runs", json={"task": "close me", "roles": ["dev"]}).json()

    response = client.post(
        f"/api/runs/{run['id']}/close", json={"status": "completed"}
    )

    assert response.status_code == 200, response.text
    closed = response.json()
    assert closed["status"] == "completed"
    assert closed["ended_at"]


def test_unknown_role_is_rejected(client):
    response = client.post(
        "/api/runs", json={"task": "bad cast", "roles": ["does-not-exist"]}
    )

    assert response.status_code == 404


def test_unknown_run_is_404(client):
    response = client.post("/api/runs/999/close", json={"status": "completed"})

    assert response.status_code == 404


def test_close_twice_is_409(client):
    run = client.post("/api/runs", json={"task": "twice", "roles": ["dev"]}).json()
    client.post(f"/api/runs/{run['id']}/close", json={"status": "completed"})

    response = client.post(f"/api/runs/{run['id']}/close", json={"status": "completed"})

    assert response.status_code == 409


def test_bad_terminal_status_is_400(client):
    run = client.post("/api/runs", json={"task": "bad status", "roles": ["dev"]}).json()

    response = client.post(f"/api/runs/{run['id']}/close", json={"status": "running"})

    assert response.status_code == 400
