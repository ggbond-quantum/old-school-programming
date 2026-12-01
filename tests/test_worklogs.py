"""Work log tests: database row plus JSONL ledger (Slice E)."""

import json
import sqlite3
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server import db, worklogs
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
    assert list(record) == ["date", "summary", "files", "commit_hash", "run_id", "session"]
    assert record["commit_hash"] == "abc123"
    assert record["run_id"] is None
    assert record["session"] == ""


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


def test_session_round_trip_and_filter(client):
    first = post_log(client, summary="sess one", session="docs/specs/a.md").json()
    second = post_log(client, summary="sess two", session="docs/specs/b.md").json()

    assert first["session"] == "docs/specs/a.md"
    assert first["run_id"] is None
    assert second["session"] == "docs/specs/b.md"

    filtered = client.get(
        "/api/worklogs", params={"session": "docs/specs/a.md"}
    ).json()

    assert [log["summary"] for log in filtered] == ["sess one"]
    assert filtered[0]["session"] == "docs/specs/a.md"


def test_missing_summary_is_rejected(client):
    response = client.post("/api/worklogs", json={"role_id": "architect"})

    assert response.status_code == 422


def direct_conn(tmp_path):
    conn = db.init_db(tmp_path / "roles.db")
    with conn:
        conn.execute(
            """INSERT INTO roles (
                id, name, title, icon, role, identity,
                communication_style, source_path, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "architect", "Architect", "Architect", "A", "Build", "Test",
                "Brief", "roles/architect/role.toml", "2026-10-31T00:00:00Z",
            ),
        )
    return conn


def test_ledger_failure_rolls_back_db_and_successful_retry_writes_once(
    tmp_path, monkeypatch
):
    conn = direct_conn(tmp_path)
    original_open = Path.open
    should_fail = True

    def fail_ledger_once(path, mode="r", *args, **kwargs):
        nonlocal should_fail
        if path.name == "worklog.jsonl" and mode == "a" and should_fail:
            should_fail = False
            raise OSError("simulated ledger failure")
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", fail_ledger_once)
    try:
        with pytest.raises(OSError, match="simulated ledger failure"):
            worklogs.add_worklog(conn, tmp_path, "architect", "retry ledger")

        assert conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 0
        assert not worklogs.ledger_path(tmp_path, "architect").exists()

        row = worklogs.add_worklog(conn, tmp_path, "architect", "retry ledger")
    finally:
        conn.close()

    assert row["summary"] == "retry ledger"
    conn = sqlite3.connect(tmp_path / "roles.db")
    try:
        assert conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 1
    finally:
        conn.close()
    lines = worklogs.ledger_path(tmp_path, "architect").read_text(
        encoding="utf-8"
    ).splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["summary"] == "retry ledger"


def test_db_commit_failure_truncates_ledger_and_successful_retry_writes_once(
    tmp_path, monkeypatch
):
    conn = direct_conn(tmp_path)
    ledger = worklogs.ledger_path(tmp_path, "architect")
    ledger.parent.mkdir(parents=True)
    original_line = '{"summary":"existing"}\n'
    ledger.write_text(original_line, encoding="utf-8")
    should_fail = True

    class FailFirstCommitConnection:
        def __init__(self, connection):
            self.connection = connection

        @property
        def in_transaction(self):
            return self.connection.in_transaction

        def execute(self, *args, **kwargs):
            return self.connection.execute(*args, **kwargs)

        def rollback(self):
            return self.connection.rollback()

        def close(self):
            return self.connection.close()

        def __enter__(self):
            self.connection.__enter__()
            return self

        def __exit__(self, exc_type, exc, traceback):
            nonlocal should_fail
            if should_fail:
                should_fail = False
                raise sqlite3.OperationalError("simulated commit failure")
            return self.connection.__exit__(exc_type, exc, traceback)

    conn = FailFirstCommitConnection(conn)
    with pytest.raises(sqlite3.OperationalError, match="simulated commit failure"):
        worklogs.add_worklog(conn, tmp_path, "architect", "retry commit")

    with sqlite3.connect(tmp_path / "roles.db") as committed_conn:
        assert committed_conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 0
    assert ledger.read_text(encoding="utf-8") == original_line

    row = worklogs.add_worklog(conn, tmp_path, "architect", "retry commit")
    conn.close()

    assert row["summary"] == "retry commit"
    conn = sqlite3.connect(tmp_path / "roles.db")
    try:
        assert conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 1
    finally:
        conn.close()
    lines = ledger.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert lines[0] == original_line.strip()
    assert json.loads(lines[1])["summary"] == "retry commit"


def test_commit_success_followed_by_error_returns_committed_row_once(tmp_path):
    conn = direct_conn(tmp_path)
    should_fail = True

    class FailAfterCommitConnection:
        def __init__(self, connection):
            self.connection = connection

        @property
        def in_transaction(self):
            return self.connection.in_transaction

        def execute(self, *args, **kwargs):
            return self.connection.execute(*args, **kwargs)

        def rollback(self):
            return self.connection.rollback()

        def close(self):
            return self.connection.close()

        def __enter__(self):
            self.connection.__enter__()
            return self

        def __exit__(self, exc_type, exc, traceback):
            result = self.connection.__exit__(exc_type, exc, traceback)
            nonlocal should_fail
            if should_fail and exc_type is None:
                should_fail = False
                raise sqlite3.OperationalError("simulated post-commit failure")
            return result

    conn = FailAfterCommitConnection(conn)
    row = worklogs.add_worklog(conn, tmp_path, "architect", "committed once")
    conn.close()

    assert row["summary"] == "committed once"
    with sqlite3.connect(tmp_path / "roles.db") as committed_conn:
        assert committed_conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 1
    lines = worklogs.ledger_path(tmp_path, "architect").read_text(
        encoding="utf-8"
    ).splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["summary"] == "committed once"


def test_result_read_failure_rolls_back_and_same_connection_retry_writes_once(tmp_path):
    conn = direct_conn(tmp_path)
    should_fail = True

    class FailFirstResultReadConnection:
        def __init__(self, connection):
            self.connection = connection

        @property
        def in_transaction(self):
            return self.connection.in_transaction

        def execute(self, sql, *args, **kwargs):
            nonlocal should_fail
            if should_fail and sql.startswith(f"SELECT {worklogs.LOG_COLUMNS}"):
                should_fail = False
                raise sqlite3.OperationalError("simulated result read failure")
            return self.connection.execute(sql, *args, **kwargs)

        def rollback(self):
            return self.connection.rollback()

        def close(self):
            return self.connection.close()

        def __enter__(self):
            self.connection.__enter__()
            return self

        def __exit__(self, exc_type, exc, traceback):
            return self.connection.__exit__(exc_type, exc, traceback)

    conn = FailFirstResultReadConnection(conn)
    with pytest.raises(sqlite3.OperationalError, match="simulated result read failure"):
        worklogs.add_worklog(conn, tmp_path, "architect", "retry result read")

    row = worklogs.add_worklog(conn, tmp_path, "architect", "retry result read")
    conn.close()

    assert row["summary"] == "retry result read"
    with sqlite3.connect(tmp_path / "roles.db") as committed_conn:
        assert committed_conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 1
    lines = worklogs.ledger_path(tmp_path, "architect").read_text(
        encoding="utf-8"
    ).splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["summary"] == "retry result read"


def test_partial_ledger_write_is_truncated_and_retry_writes_once(tmp_path, monkeypatch):
    conn = direct_conn(tmp_path)
    ledger = worklogs.ledger_path(tmp_path, "architect")
    ledger.parent.mkdir(parents=True)
    original_line = '{"summary":"existing"}\n'
    ledger.write_text(original_line, encoding="utf-8")
    original_open = Path.open
    should_fail = True

    class PartialWrite:
        def __init__(self, handle):
            self.handle = handle

        def __enter__(self):
            self.handle.__enter__()
            return self

        def __exit__(self, exc_type, exc, traceback):
            return self.handle.__exit__(exc_type, exc, traceback)

        def write(self, text):
            self.handle.write(text[:12])
            self.handle.flush()
            raise OSError("simulated partial ledger write")

    def fail_partial_write_once(path, mode="r", *args, **kwargs):
        nonlocal should_fail
        handle = original_open(path, mode, *args, **kwargs)
        if path == ledger and mode == "a" and should_fail:
            should_fail = False
            return PartialWrite(handle)
        return handle

    monkeypatch.setattr(Path, "open", fail_partial_write_once)
    with pytest.raises(OSError, match="simulated partial ledger write"):
        worklogs.add_worklog(conn, tmp_path, "architect", "retry partial write")

    assert conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 0
    assert ledger.read_text(encoding="utf-8") == original_line

    row = worklogs.add_worklog(conn, tmp_path, "architect", "retry partial write")
    conn.close()

    assert row["summary"] == "retry partial write"
    with sqlite3.connect(tmp_path / "roles.db") as committed_conn:
        assert committed_conn.execute("SELECT COUNT(*) FROM worklogs").fetchone()[0] == 1
    lines = ledger.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert lines[0] == original_line.strip()
    assert json.loads(lines[1])["summary"] == "retry partial write"


def test_failed_same_role_writer_cannot_truncate_committed_append(tmp_path, monkeypatch):
    db_path = tmp_path / "roles.db"
    first_conn = direct_conn(tmp_path)
    second_conn = db.connect(db_path)
    ledger = worklogs.ledger_path(tmp_path, "architect")
    ledger.parent.mkdir(parents=True)
    original_line = '{"summary":"existing"}\n'
    ledger.write_text(original_line, encoding="utf-8")

    second_has_size = threading.Event()
    first_finished = threading.Event()
    errors = []
    second_stat_calls = 0
    original_stat = Path.stat
    original_open = Path.open

    def controlled_stat(path, *args, **kwargs):
        nonlocal second_stat_calls
        result = original_stat(path, *args, **kwargs)
        if threading.current_thread().name == "worklog-b" and path == ledger:
            second_stat_calls += 1
            if second_stat_calls == 1:
                second_has_size.set()
                first_finished.wait(timeout=1)
        return result

    def fail_second_append(path, mode="r", *args, **kwargs):
        if (
            threading.current_thread().name == "worklog-b"
            and path == ledger
            and mode == "a"
        ):
            raise OSError("simulated second writer failure")
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", controlled_stat)
    monkeypatch.setattr(Path, "open", fail_second_append)

    def write_first():
        try:
            worklogs.add_worklog(first_conn, tmp_path, "architect", "A")
        except BaseException as exc:
            errors.append(exc)
        finally:
            first_finished.set()

    def write_second():
        try:
            worklogs.add_worklog(second_conn, tmp_path, "architect", "B")
        except OSError as exc:
            if str(exc) != "simulated second writer failure":
                errors.append(exc)
        except BaseException as exc:
            errors.append(exc)
        else:
            errors.append(AssertionError("second writer unexpectedly succeeded"))

    second = threading.Thread(target=write_second, name="worklog-b", daemon=True)
    first = threading.Thread(target=write_first, name="worklog-a", daemon=True)
    second.start()
    assert second_has_size.wait(timeout=2)
    first.start()
    first.join(timeout=4)
    second.join(timeout=4)
    assert not first.is_alive()
    assert not second.is_alive()
    first_conn.close()
    second_conn.close()
    assert errors == []

    with sqlite3.connect(db_path) as committed_conn:
        summaries = committed_conn.execute(
            "SELECT summary FROM worklogs ORDER BY id"
        ).fetchall()
    assert summaries == [("A",)]
    lines = ledger.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert lines[0] == original_line.strip()
    assert json.loads(lines[1])["summary"] == "A"
