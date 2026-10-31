"""Commit request listing and detail (M3)."""

import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from server.app import create_app

ROLES = Path(__file__).resolve().parents[1] / "roles"


def init_repo(repo: Path) -> None:
    repo.mkdir()
    for args in (
        ["git", "init"],
        ["git", "config", "user.email", "test@example.com"],
        ["git", "config", "user.name", "Test"],
    ):
        subprocess.run(args, cwd=repo, check=True, capture_output=True)
    (repo / "a.txt").write_text("a\n", encoding="utf-8")
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    subprocess.run(["git", "add", "a.txt", "b.txt"], cwd=repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True
    )


def test_create_with_unknown_run_is_rejected(tmp_path):
    repo = tmp_path / "repo"
    init_repo(repo)
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=repo)

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(
            "/api/commits/requests",
            json={
                "role_id": "dev",
                "task": "update a",
                "message": "Update a",
                "files": ["a.txt"],
                "run_id": 999999,
            },
        )

    assert response.status_code == 404, response.text
    assert response.json() == {"detail": "unknown run '999999'"}


def test_list_filter_and_detail(tmp_path):
    repo = tmp_path / "repo"
    init_repo(repo)
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=repo)

    with TestClient(app) as client:
        (repo / "a.txt").write_text("a2\n", encoding="utf-8")
        (repo / "b.txt").write_text("b2\n", encoding="utf-8")
        first = client.post(
            "/api/commits/requests",
            json={
                "role_id": "dev",
                "task": "update a",
                "message": "Update a",
                "files": ["a.txt"],
            },
        ).json()
        second = client.post(
            "/api/commits/requests",
            json={
                "role_id": "dev",
                "task": "update b",
                "message": "Update b",
                "files": ["b.txt"],
            },
        ).json()

        listed = client.get("/api/commits/requests").json()
        assert [item["id"] for item in listed] == [second["id"], first["id"]]

        pending = client.get("/api/commits/requests", params={"status": "pending"}).json()
        assert len(pending) == 2

        detail = client.get(f"/api/commits/requests/{first['id']}").json()
        assert detail["message"] == "Update a"
        assert detail["files"] == ["a.txt"]

        assert client.get("/api/commits/requests/999").status_code == 404
        assert (
            client.get("/api/commits/requests", params={"status": "nope"}).status_code
            == 400
        )

        approved = client.post(f"/api/commits/requests/{second['id']}/approve").json()
        committed = client.get(
            "/api/commits/requests", params={"status": "committed"}
        ).json()
        assert [item["id"] for item in committed] == [approved["id"]]

        by_role = client.get(
            "/api/commits/requests", params={"role_id": "dev"}
        ).json()
        assert len(by_role) == 2
