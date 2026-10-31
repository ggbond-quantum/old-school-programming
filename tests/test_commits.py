"""Commit gate tests against a throwaway git repository (Slice F)."""

import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app
from server import commits

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "roles"


def git(repo, *args):
    result = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8"
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


@pytest.fixture
def repo(tmp_path):
    work = tmp_path / "repo"
    work.mkdir()
    git(work, "init", "-q")
    git(work, "config", "user.email", "test@example.com")
    git(work, "config", "user.name", "Test")
    (work / "a.txt").write_text("one\n", encoding="utf-8")
    (work / "b.txt").write_text("two\n", encoding="utf-8")
    git(work, "add", "--", "a.txt", "b.txt")
    git(work, "commit", "-q", "-m", "initial")
    (work / "a.txt").write_text("one changed\n", encoding="utf-8")
    (work / "b.txt").write_text("two changed\n", encoding="utf-8")
    return work


@pytest.fixture
def client(tmp_path, repo):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=repo)
    with TestClient(app) as test_client:
        yield test_client


def create_request(client, files=None, message="Update a", role_id="dev"):
    return client.post(
        "/api/commits/requests",
        json={
            "role_id": role_id,
            "task": "Commit gate test",
            "message": message,
            "files": files or ["a.txt"],
        },
    )


def test_create_returns_pending_request(client):
    response = create_request(client)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending"
    assert body["files"] == ["a.txt"]


def test_approve_commits_exactly_the_listed_files(client, repo):
    request_id = create_request(client).json()["id"]
    before = git(repo, "rev-parse", "HEAD")

    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "committed"
    assert body["commit_hash"] == git(repo, "rev-parse", "HEAD")
    assert body["commit_hash"] != before
    assert git(repo, "show", "--name-only", "--format=", "HEAD") == "a.txt"
    assert "b.txt" in git(repo, "status", "--porcelain")


def test_reject_leaves_the_tree_unchanged(client, repo):
    request_id = create_request(client).json()["id"]
    before = git(repo, "rev-parse", "HEAD")

    response = client.post(
        f"/api/commits/requests/{request_id}/reject",
        json={"note": "not yet"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
    assert response.json()["decision_note"] == "not yet"
    assert git(repo, "rev-parse", "HEAD") == before


def test_stale_tree_returns_409(client, repo):
    request_id = create_request(client).json()["id"]
    (repo / "a.txt").write_text("changed again\n", encoding="utf-8")
    before = git(repo, "rev-parse", "HEAD")

    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 409
    assert "TREE_CHANGED" in response.json()["detail"]
    assert git(repo, "rev-parse", "HEAD") == before


def test_stale_same_size_suffix_after_16_kib_returns_409(client, repo):
    original = b"a" * (16 * 1024 + 8) + b"old-tail\n"
    changed = b"a" * (16 * 1024 + 8) + b"new-tail\n"
    (repo / "a.txt").write_bytes(original)
    request_id = create_request(client).json()["id"]
    before = git(repo, "rev-parse", "HEAD")

    (repo / "a.txt").write_bytes(changed)
    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 409
    assert "TREE_CHANGED" in response.json()["detail"]
    assert git(repo, "rev-parse", "HEAD") == before


def test_stale_binary_content_returns_409(client, repo):
    binary = repo / "binary.bin"
    binary.write_bytes(b"\xff" + b"\x00" * 31)
    request_id = create_request(client, files=["binary.bin"]).json()["id"]
    before = git(repo, "rev-parse", "HEAD")

    binary.write_bytes(b"\xff" + b"\x00" * 30 + b"\x01")
    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 409
    assert "TREE_CHANGED" in response.json()["detail"]
    assert git(repo, "rev-parse", "HEAD") == before


def test_directory_request_is_rejected(client, repo):
    nested = repo / "nested"
    nested.mkdir()
    (nested / "file.txt").write_text("content\n", encoding="utf-8")
    before = git(repo, "rev-parse", "HEAD")

    response = create_request(client, files=["nested"])

    assert response.status_code == 400
    assert "BAD_FILE_PATH" in response.json()["detail"]
    assert git(repo, "rev-parse", "HEAD") == before


def test_never_runs_a_push(client, monkeypatch):
    calls = []
    real_run = subprocess.run

    def record(args, *rest, **kwargs):
        calls.append(list(args))
        return real_run(args, *rest, **kwargs)

    monkeypatch.setattr(commits.subprocess, "run", record)
    request_id = create_request(client).json()["id"]
    client.post(f"/api/commits/requests/{request_id}/approve")

    assert calls
    assert not any("push" in call for call in calls)
