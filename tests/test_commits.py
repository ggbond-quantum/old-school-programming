"""Commit gate tests against a throwaway git repository (Slice F)."""

import sqlite3
import subprocess
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app
from server import commits
from server.db import connect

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


def test_staged_blob_change_after_request_returns_409(client, repo):
    approved = "approved worktree\n"
    (repo / "a.txt").write_text("staged at request\n", encoding="utf-8")
    git(repo, "add", "--", "a.txt")
    (repo / "a.txt").write_text(approved, encoding="utf-8")
    request_id = create_request(client).json()["id"]
    before = git(repo, "rev-parse", "HEAD")

    (repo / "a.txt").write_text("unapproved staged\n", encoding="utf-8")
    git(repo, "add", "--", "a.txt")
    (repo / "a.txt").write_text(approved, encoding="utf-8")
    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 409
    assert "TREE_CHANGED" in response.json()["detail"]
    assert git(repo, "rev-parse", "HEAD") == before


def test_edit_between_check_and_commit_cannot_commit_unapproved_blob(
    client, repo, monkeypatch
):
    request_id = create_request(client).json()["id"]
    approved = (repo / "a.txt").read_text(encoding="utf-8")
    real_run_git = commits._run_git

    def edit_before_commit(root, *args, **kwargs):
        if args[0] == "commit":
            (repo / "a.txt").write_text("unapproved at commit\n", encoding="utf-8")
            git(repo, "add", "--", "a.txt")
        return real_run_git(root, *args, **kwargs)

    monkeypatch.setattr(commits, "_run_git", edit_before_commit)
    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 200
    assert git(repo, "show", "HEAD:a.txt") == approved.strip()


def test_repository_approvals_are_serialized(client, repo, tmp_path, monkeypatch):
    first_id = create_request(client).json()["id"]
    second_id = create_request(client, files=["b.txt"], message="Update b").json()["id"]
    real_run_git = commits._run_git
    first_entered = threading.Event()
    second_entered = threading.Event()
    release_first = threading.Event()
    call_lock = threading.Lock()
    add_calls = 0
    results = []
    errors = []

    def controlled_git(root, *args, **kwargs):
        nonlocal add_calls
        if args[0] == "add":
            with call_lock:
                add_calls += 1
                call_number = add_calls
            if call_number == 1:
                first_entered.set()
                if not release_first.wait(5):
                    raise RuntimeError("timed out waiting to release first approval")
            else:
                second_entered.set()
        return real_run_git(root, *args, **kwargs)

    def approve(request_id):
        conn = connect(tmp_path / "roles.db")
        try:
            results.append(commits.approve_request(conn, repo, request_id))
        except Exception as exc:
            errors.append(exc)
        finally:
            conn.close()

    monkeypatch.setattr(commits, "_run_git", controlled_git)
    first = threading.Thread(target=approve, args=(first_id,))
    second = threading.Thread(target=approve, args=(second_id,))
    first.start()
    assert first_entered.wait(2)
    second.start()
    overlapped = second_entered.wait(0.2)
    release_first.set()
    first.join(5)
    second.join(5)

    assert not overlapped
    assert not first.is_alive()
    assert not second.is_alive()
    assert errors == []
    assert [result["status"] for result in results] == ["committed", "committed"]


def test_concurrent_approve_and_reject_have_one_winner(
    client, repo, tmp_path, monkeypatch
):
    request_id = create_request(client).json()["id"]
    before = int(git(repo, "rev-list", "--count", "HEAD"))
    real_commit = commits._commit_approved_blobs
    approval_committing = threading.Event()
    release_approval = threading.Event()
    outcomes = {}

    def pause_before_commit(*args, **kwargs):
        approval_committing.set()
        assert release_approval.wait(5)
        return real_commit(*args, **kwargs)

    def approve():
        conn = connect(tmp_path / "roles.db")
        try:
            outcomes["approve"] = commits.approve_request(conn, repo, request_id)
        except Exception as exc:
            outcomes["approve"] = exc
        finally:
            conn.close()

    def reject():
        conn = connect(tmp_path / "roles.db")
        try:
            outcomes["reject"] = commits.reject_request(conn, request_id)
        except Exception as exc:
            outcomes["reject"] = exc
        finally:
            conn.close()

    monkeypatch.setattr(commits, "_commit_approved_blobs", pause_before_commit)
    approval = threading.Thread(target=approve)
    rejection = threading.Thread(target=reject)
    approval.start()
    assert approval_committing.wait(2)
    rejection.start()
    rejection.join(5)
    assert not rejection.is_alive()
    release_approval.set()
    approval.join(5)
    assert not approval.is_alive()

    assert outcomes["approve"]["status"] == "committed"
    assert isinstance(outcomes["reject"], commits.CommitGateError)
    assert outcomes["reject"].status_code == 409
    assert "REQUEST_NOT_PENDING" in outcomes["reject"].detail
    assert int(git(repo, "rev-list", "--count", "HEAD")) == before + 1
    assert client.get(f"/api/commits/requests/{request_id}").json()["status"] == "committed"


def test_git_failure_does_not_leave_committed_request(
    client, repo, tmp_path, monkeypatch
):
    request_id = create_request(client).json()["id"]
    before = int(git(repo, "rev-list", "--count", "HEAD"))

    def fail_commit(*args, **kwargs):
        raise commits.CommitGateError("git commit failed: simulated", 500)

    monkeypatch.setattr(commits, "_commit_approved_blobs", fail_commit)
    conn = connect(tmp_path / "roles.db")
    try:
        with pytest.raises(commits.CommitGateError, match="simulated"):
            commits.approve_request(conn, repo, request_id)
    finally:
        conn.close()

    request = client.get(f"/api/commits/requests/{request_id}").json()
    assert request["status"] == "pending"
    assert request["commit_hash"] is None
    assert int(git(repo, "rev-list", "--count", "HEAD")) == before


def test_post_commit_database_failure_recovers_on_approval_retry(
    client, repo, tmp_path, monkeypatch
):
    request_id = create_request(client).json()["id"]
    before = int(git(repo, "rev-list", "--count", "HEAD"))
    conn = connect(tmp_path / "roles.db")
    real_run_git = commits._run_git
    commit_completed = False
    failed_once = False

    def observe_commit(*args, **kwargs):
        nonlocal commit_completed
        result = real_run_git(*args, **kwargs)
        if args[1] == "commit":
            commit_completed = True
        return result

    class FailFinalUpdateOnce:
        def execute(self, sql, parameters=()):
            nonlocal failed_once
            if (
                commit_completed
                and not failed_once
                and "UPDATE commit_requests SET status = ?, commit_hash = ?" in sql
            ):
                failed_once = True
                raise sqlite3.OperationalError("simulated post-commit database failure")
            return conn.execute(sql, parameters)

        def __enter__(self):
            conn.__enter__()
            return self

        def __exit__(self, *args):
            return conn.__exit__(*args)

    monkeypatch.setattr(commits, "_run_git", observe_commit)
    try:
        with pytest.raises(sqlite3.OperationalError, match="post-commit"):
            commits.approve_request(FailFinalUpdateOnce(), repo, request_id)
    finally:
        conn.close()

    commit_hash = git(repo, "rev-parse", "HEAD")
    interrupted = client.get(f"/api/commits/requests/{request_id}").json()
    assert failed_once
    assert interrupted["status"] == "approving"
    assert interrupted["commit_hash"] is None
    assert int(git(repo, "rev-list", "--count", "HEAD")) == before + 1

    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 200, response.text
    recovered = response.json()
    assert recovered["status"] == "committed"
    assert recovered["commit_hash"] == commit_hash
    assert int(git(repo, "rev-list", "--count", "HEAD")) == before + 1
    assert git(repo, "show", "--name-only", "--format=", "HEAD") == "a.txt"
    assert "b.txt" in git(repo, "status", "--porcelain")


def test_approval_retry_rejects_head_not_created_by_request(
    client, repo, tmp_path
):
    request_id = create_request(client).json()["id"]
    other_id = create_request(client, files=["b.txt"], message="Other request").json()["id"]
    before = int(git(repo, "rev-list", "--count", "HEAD"))
    conn = connect(tmp_path / "roles.db")
    try:
        commits._claim_request(conn, request_id, commits.APPROVING, "")
    finally:
        conn.close()
    git(repo, "add", "--", "b.txt")
    git(repo, "commit", "-q", "-m", "Update a")
    foreign_head = git(repo, "rev-parse", "HEAD")

    response = client.post(f"/api/commits/requests/{request_id}/approve")

    assert response.status_code == 409
    assert "COMMIT_RECOVERY_MISMATCH" in response.json()["detail"]
    interrupted = client.get(f"/api/commits/requests/{request_id}").json()
    assert interrupted["status"] == "approving"
    assert interrupted["commit_hash"] is None
    assert client.get(f"/api/commits/requests/{other_id}").json()["status"] == "pending"
    assert git(repo, "rev-parse", "HEAD") == foreign_head
    assert int(git(repo, "rev-list", "--count", "HEAD")) == before + 1


def test_concurrent_request_transactions_do_not_share_commit_or_rollback(
    repo, tmp_path, monkeypatch
):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES, root=repo)
    real_create_request = commits.create_request
    failed_inserted = threading.Event()
    success_insert_attempted = threading.Event()
    success_inserted = threading.Event()
    release_failed = threading.Event()
    release_success = threading.Event()
    connections = {}
    responses = {}

    class ControlledConnection:
        def __init__(self, conn, task):
            self.conn = conn
            self.task = task

        def execute(self, sql, parameters=()):
            inserting = "INSERT INTO commit_requests" in sql
            if inserting and self.task == "success":
                success_insert_attempted.set()
            cursor = self.conn.execute(sql, parameters)
            if inserting and self.task == "failed":
                failed_inserted.set()
                if not release_failed.wait(5):
                    raise RuntimeError("timed out waiting to roll back failed request")
                raise RuntimeError("simulated failure after insert")
            if inserting and self.task == "success":
                success_inserted.set()
                if not release_success.wait(5):
                    raise RuntimeError("timed out waiting to commit successful request")
            return cursor

        def __enter__(self):
            self.conn.__enter__()
            return self

        def __exit__(self, *args):
            return self.conn.__exit__(*args)

    def controlled_create(conn, root, role_id, task, *args):
        connections[task] = conn
        controlled = ControlledConnection(conn, task)
        return real_create_request(controlled, root, role_id, task, *args)

    monkeypatch.setattr(commits, "create_request", controlled_create)
    with TestClient(app, raise_server_exceptions=False) as client:
        def send(task, filename):
            try:
                responses[task] = client.post(
                    "/api/commits/requests",
                    json={
                        "role_id": "dev",
                        "task": task,
                        "message": f"Update {filename}",
                        "files": [filename],
                    },
                )
            except Exception as exc:
                responses[task] = exc

        failed = threading.Thread(target=send, args=("failed", "a.txt"))
        success = threading.Thread(target=send, args=("success", "b.txt"))
        try:
            failed.start()
            assert failed_inserted.wait(2)
            success.start()
            assert success_insert_attempted.wait(2)
            if connections["failed"] is connections["success"]:
                assert success_inserted.wait(2)
            release_failed.set()
            failed.join(5)
        finally:
            release_failed.set()
            release_success.set()
            for thread in (failed, success):
                if thread.ident is not None:
                    thread.join(5)

        assert not failed.is_alive()
        assert not success.is_alive()
        assert responses["failed"].status_code == 500
        assert responses["success"].status_code == 201
        rows = client.get("/api/commits/requests").json()
        assert [(row["task"], row["status"]) for row in rows] == [
            ("success", "pending")
        ]
        assert connections["failed"] is not connections["success"]

    for conn in connections.values():
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            conn.execute("SELECT 1")
