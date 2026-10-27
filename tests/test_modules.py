"""Module snapshot tests (Slice G)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from scripts.osp_graph import extract_imports
from server.app import create_app

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "roles"


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=ROOT)
    with TestClient(app) as test_client:
        yield test_client


def test_refresh_stores_a_real_snapshot(client):
    response = client.post("/api/modules/refresh")

    assert response.status_code == 200
    payload = response.json()
    snapshot = payload["snapshot"]
    graph = extract_imports(str(ROOT))

    assert snapshot["node_count"] == len(graph["nodes"])
    assert snapshot["edge_count"] == len(graph["edges"])
    assert snapshot["isolated_count"] > 0
    assert len(payload["modules"]) == snapshot["node_count"]
    assert len(payload["edges"]) == snapshot["edge_count"]

    by_name = {module["module"]: module for module in payload["modules"]}
    assert any(module["purpose"] for module in payload["modules"])
    assert any(module["isolated"] == 1 for module in payload["modules"])
    connected = [name for name, module in by_name.items() if not module["isolated"]]
    assert all(by_name[name]["community"] is not None for name in connected)


def test_latest_snapshot_is_returned(client):
    created = client.post("/api/modules/refresh").json()

    response = client.get("/api/modules")

    assert response.status_code == 200
    payload = response.json()
    assert payload["snapshot"]["id"] == created["snapshot"]["id"]
    assert len(payload["modules"]) == created["snapshot"]["node_count"]


def test_second_refresh_replaces_the_snapshot(client):
    first = client.post("/api/modules/refresh").json()
    second = client.post("/api/modules/refresh").json()

    assert second["snapshot"]["id"] != first["snapshot"]["id"]
    count = client.app.state.conn.execute(
        "SELECT COUNT(*) FROM graph_snapshots"
    ).fetchone()[0]
    assert count == 1
    assert client.get("/api/modules").json()["snapshot"]["id"] == second["snapshot"]["id"]
