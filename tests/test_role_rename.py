"""Role-id migration: dry-run, apply, and refusal cases (phase 2)."""

import json
import sqlite3
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from server.app import create_app

ROLE_TOML = """[role]
id = "{role_id}"
name = "{name}"
title = "Architect"
icon = "🏗️"
role = "System architect"
identity = "Keeps invariants explicit."
communication_style = "Direct."
principles = ["Evidence over claims"]

[activation]
prepend = []
append = []
persistent_facts = []

[[menu]]
code = "CA"
description = "Check architecture"
prompt = "Review the architecture invariants."
"""

SKILL_MD = """# Role

This package lives in `roles/{role_id}/`.

Load: `node scripts/roleloader.mjs load {role_id} --json`.
"""


def write_package(roles_dir: Path, role_id: str, name: str) -> None:
    package = roles_dir / role_id
    package.mkdir(parents=True)
    (package / "role.toml").write_text(
        ROLE_TOML.format(role_id=role_id, name=name), encoding="utf-8"
    )
    (package / "SKILL.md").write_text(
        SKILL_MD.format(role_id=role_id), encoding="utf-8"
    )


def init_repo(repo: Path) -> None:
    repo.mkdir()
    for args in (
        ["git", "init"],
        ["git", "config", "user.email", "test@example.com"],
        ["git", "config", "user.name", "Test"],
    ):
        subprocess.run(args, cwd=repo, check=True, capture_output=True)
    (repo / "a.txt").write_text("a\n", encoding="utf-8")
    subprocess.run(["git", "add", "a.txt"], cwd=repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True
    )


def build_client(tmp_path: Path, role_ids=("architect",), roles_dir: Path | None = None):
    repo = tmp_path / "repo"
    init_repo(repo)
    roles = roles_dir or (repo / "roles")
    roles.mkdir(exist_ok=True)
    for index, role_id in enumerate(role_ids):
        write_package(roles, role_id, f"Persona {index}")
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=roles, root=repo)
    return repo, roles, TestClient(app)


def seed_history(client, repo: Path) -> None:
    log = client.post(
        "/api/worklogs",
        json={"role_id": "architect", "summary": "Before the id migration"},
    )
    assert log.status_code == 201, log.text
    (repo / "a.txt").write_text("a2\n", encoding="utf-8")
    request = client.post(
        "/api/commits/requests",
        json={
            "role_id": "architect",
            "task": "Change a",
            "message": "Change a",
            "files": ["a.txt"],
        },
    )
    assert request.status_code == 201, request.text
    run = client.post(
        "/api/runs",
        json={"task": "Migrate role id", "roles": ["architect"]},
    )
    assert run.status_code == 201, run.text


def test_dry_run_changes_nothing(tmp_path):
    repo, _, client = build_client(tmp_path)
    with client:
        seed_history(client, repo)

        response = client.post(
            "/api/roles/architect/rename",
            json={"new_id": "win", "dry_run": True},
        )

        assert response.status_code == 200, response.text
        plan = response.json()
        assert plan["dry_run"] is True
        assert plan["updated"] == {"menu": 1, "worklogs": 1, "commit_requests": 1, "runs": 1}

        assert client.get("/api/roles/architect").status_code == 200
        assert client.get("/api/roles/win").status_code == 404
        assert len(client.get("/api/worklogs", params={"role_id": "architect"}).json()) == 1
        assert client.get("/api/commits/requests", params={"role_id": "architect"}).json()[0]["role_id"] == "architect"
        assert client.get("/api/runs").json()[0]["roles"] == ["architect"]


def test_apply_moves_every_reference(tmp_path):
    repo, _, client = build_client(tmp_path)
    with client:
        seed_history(client, repo)

        response = client.post(
            "/api/roles/architect/rename",
            json={"new_id": "win", "dry_run": False},
        )

        assert response.status_code == 200, response.text
        result = response.json()
        assert result["new_id"] == "win"
        assert result["updated"]["worklogs"] == 1

        assert client.get("/api/roles/architect").status_code == 404
        profile = client.get("/api/roles/win").json()
        assert profile["id"] == "win"
        assert profile["menu"][0]["code"] == "CA"
        assert profile["source_path"].endswith("roles\\win") or profile["source_path"].endswith("roles/win")

        history = client.get("/api/worklogs", params={"role_id": "win"}).json()
        assert [item["summary"] for item in history] == ["Before the id migration"]
        assert client.get("/api/worklogs", params={"role_id": "architect"}).json() == []

        requests = client.get("/api/commits/requests", params={"role_id": "win"}).json()
        assert len(requests) == 1
        assert requests[0]["role_id"] == "win"
        assert client.get("/api/commits/requests", params={"role_id": "architect"}).json() == []

        runs = client.get("/api/runs").json()
        assert runs[0]["roles"] == ["win"]

    conn = sqlite3.connect(tmp_path / "roles.db")
    try:
        events = conn.execute(
            "SELECT event, old_id, new_id FROM role_events"
        ).fetchall()
        old_rows = conn.execute(
            "SELECT COUNT(*) FROM roles WHERE id = 'architect'"
        ).fetchone()[0]
    finally:
        conn.close()
    assert events == [("id_rename", "architect", "win")]
    assert old_rows == 0


def test_refusals_are_explicit(tmp_path):
    repo, roles, client = build_client(tmp_path, role_ids=("architect", "win"))
    with client:
        assert (
            client.post(
                "/api/roles/architect/rename",
                json={"new_id": "Win"},
            ).status_code
            == 400
        )
        assert (
            client.post(
                "/api/roles/architect/rename",
                json={"new_id": "architect"},
            ).status_code
            == 400
        )
        assert (
            client.post(
                "/api/roles/ghost/rename",
                json={"new_id": "win"},
            ).status_code
            == 404
        )
        assert (
            client.post(
                "/api/roles/architect/rename",
                json={"new_id": "win"},
            ).status_code
            == 409
        )


def test_runtime_roles_are_out_of_scope(tmp_path):
    runtime_roles = tmp_path / "runtime-roles"
    runtime_roles.mkdir()
    write_package(runtime_roles, "architect", "Winston")
    repo, _, client = build_client(tmp_path, role_ids=(), roles_dir=runtime_roles)
    with client:
        response = client.post(
            "/api/roles/architect/rename",
            json={"new_id": "win", "dry_run": True},
        )

    assert response.status_code == 409
    assert "project" in response.json()["detail"].lower()
