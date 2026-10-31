"""End-to-end orchestration: run -> request -> approve -> log -> close (M3)."""

import json
import shutil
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
    (repo / "README.md").write_text("# demo\n", encoding="utf-8")
    subprocess.run(["git", "add", "README.md"], cwd=repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True
    )


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def test_run_request_approve_log_close(tmp_path):
    repo = tmp_path / "repo"
    init_repo(repo)
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=repo)

    with TestClient(app) as client:
        run = client.post(
            "/api/runs",
            json={
                "task": "Build the demo feature",
                "roles": ["dev", "engineer"],
                "server_started": True,
            },
        ).json()

        (repo / "feature.txt").write_text("one\n", encoding="utf-8")
        request = client.post(
            "/api/commits/requests",
            json={
                "role_id": "dev",
                "run_id": run["id"],
                "task": "Build the demo feature",
                "message": "Add the demo feature",
                "files": ["feature.txt"],
                "evidence": "pytest: 1 passed",
            },
        ).json()
        assert request["status"] == "pending"

        approved = client.post(
            f"/api/commits/requests/{request['id']}/approve",
            json={"note": "evidence verified"},
        ).json()
        assert approved["status"] == "committed"
        commit_hash = approved["commit_hash"]
        assert len(commit_hash) == 40
        assert git(repo, "log", "-1", "--format=%s") == "Add the demo feature"

        log = client.post(
            "/api/worklogs",
            json={
                "role_id": "dev",
                "run_id": run["id"],
                "summary": "Added the demo feature",
                "files": ["feature.txt"],
                "commit_hash": commit_hash,
            },
        ).json()
        assert log["commit_hash"] == commit_hash
        assert log["run_id"] == run["id"]

        ledger = repo / ".osp" / "roles" / "dev" / "worklog.jsonl"
        assert ledger.is_file()
        record = json.loads(ledger.read_text(encoding="utf-8").splitlines()[-1])
        assert record["commit_hash"] == commit_hash

        closed = client.post(
            f"/api/runs/{run['id']}/close", json={"status": "completed"}
        ).json()
        assert closed["status"] == "completed"
        assert client.get("/api/runs").json()[0]["status"] == "completed"

        before = git(repo, "rev-list", "--count", "HEAD")
        (repo / "other.txt").write_text("x\n", encoding="utf-8")
        rejected_request = client.post(
            "/api/commits/requests",
            json={
                "role_id": "engineer",
                "run_id": run["id"],
                "task": "Add another file",
                "message": "Add another file",
                "files": ["other.txt"],
            },
        ).json()
        rejected = client.post(
            f"/api/commits/requests/{rejected_request['id']}/reject",
            json={"note": "not needed"},
        ).json()
        assert rejected["status"] == "rejected"
        assert "other.txt" in git(repo, "status", "--porcelain", "--", "other.txt")
        assert git(repo, "rev-list", "--count", "HEAD") == before


def test_deleted_role_keeps_history_and_can_be_restored(tmp_path):
    repo = tmp_path / "repo"
    init_repo(repo)
    roles_copy = tmp_path / "roles"
    shutil.copytree(ROLES, roles_copy)
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=roles_copy, root=repo)

    with TestClient(app) as client:
        run_response = client.post(
            "/api/runs", json={"task": "Retain history", "roles": ["dev"]}
        )
        assert run_response.status_code == 201, run_response.text
        run = run_response.json()
        log_response = client.post(
            "/api/worklogs",
            json={"role_id": "dev", "run_id": run["id"], "summary": "Before deletion"},
        )
        assert log_response.status_code == 201, log_response.text
        log = log_response.json()
        (repo / "feature.txt").write_text("one\n", encoding="utf-8")
        request_response = client.post(
            "/api/commits/requests",
            json={
                "role_id": "dev",
                "run_id": run["id"],
                "task": "Retain history",
                "message": "Add a feature",
                "files": ["feature.txt"],
            },
        )
        assert request_response.status_code == 201, request_response.text
        request = request_response.json()

        shutil.rmtree(roles_copy / "dev")
        sync_response = client.post("/api/roles/sync")
        assert sync_response.status_code == 200, sync_response.text

        rejected = client.post(
            "/api/runs", json={"task": "Use deleted role", "roles": ["dev"]}
        )
        assert rejected.status_code == 404, rejected.text
        assert "dev" not in {role["id"] for role in client.get("/api/roles").json()}
        assert client.get("/api/roles/dev").status_code == 404
        assert run["id"] in {item["id"] for item in client.get("/api/runs").json()}
        assert log["id"] in {
            item["id"] for item in client.get("/api/worklogs?role_id=dev").json()
        }
        historical_request = client.get(f"/api/commits/requests/{request['id']}")
        assert historical_request.status_code == 200
        assert historical_request.json()["role_id"] == "dev"

        shutil.copytree(ROLES / "dev", roles_copy / "dev")
        assert client.post("/api/roles/sync").status_code == 200
        restored = client.post(
            "/api/runs", json={"task": "Use restored role", "roles": ["dev"]}
        )
        assert restored.status_code == 201, restored.text
