"""Activation bundle tests (Slice D)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "roles"


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES)
    with TestClient(app) as test_client:
        yield test_client


def seed_worklogs(client, role_id, count):
    conn = client.app.state.conn
    for index in range(1, count + 1):
        conn.execute(
            "INSERT INTO worklogs (role_id, date, summary, files, commit_hash, run_id, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (role_id, f"2026-10-{10 + index:02d}", f"log {index}", "[]", None, None, "now"),
        )
    conn.commit()


def test_activation_bundle_has_every_section(client):
    seed_worklogs(client, "architect", 6)

    response = client.get("/api/roles/architect/activation")

    assert response.status_code == 200
    bundle = response.json()
    assert bundle["profile"]["name"] == "Winston"
    assert "Winston" in bundle["skill_md"]
    assert len(bundle["worklogs"]) == 5
    assert bundle["worklogs"][0]["summary"] == "log 6"
    assert len(bundle["adrs"]) == 5
    assert all(entry["name"].endswith(".md") for entry in bundle["adrs"])
    assert all(entry["title"] for entry in bundle["adrs"])
    assert bundle["context_excerpt"].strip()


def test_activation_unknown_role_returns_404(client):
    response = client.get("/api/roles/ghost/activation")

    assert response.status_code == 404
