"""Database schema tests (Slice B)."""

import sqlite3

import pytest

from server.db import EXPECTED_TABLES, init_db

EXPECTED = {
    "roles",
    "role_menu",
    "worklogs",
    "workflow_runs",
    "commit_requests",
    "role_events",
    "graph_snapshots",
    "modules",
    "module_edges",
}


def test_schema_creates_every_table(tmp_path):
    conn = init_db(tmp_path / "roles.db")

    names = {
        row["name"]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }

    assert EXPECTED_TABLES == EXPECTED
    assert EXPECTED <= names


def test_worklogs_and_commit_requests_store_a_session(tmp_path):
    conn = init_db(tmp_path / "roles.db")

    for table in ("worklogs", "commit_requests"):
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
        assert "session" in columns, table


def test_foreign_keys_and_wal_are_on(tmp_path):
    conn = init_db(tmp_path / "roles.db")

    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"


def test_second_init_changes_nothing(tmp_path):
    db_file = tmp_path / "roles.db"
    first = init_db(db_file).execute(
        "SELECT type, name, sql FROM sqlite_master ORDER BY name"
    ).fetchall()
    init_db(db_file).close()

    conn = init_db(db_file)
    second = conn.execute(
        "SELECT type, name, sql FROM sqlite_master ORDER BY name"
    ).fetchall()

    assert [tuple(row) for row in first] == [tuple(row) for row in second]


def test_foreign_key_is_enforced(tmp_path):
    conn = init_db(tmp_path / "roles.db")

    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO role_menu (role_id, code, description, prompt, sort_order) "
            "VALUES ('ghost', 'X', 'd', 'p', 1)"
        )


def test_menu_needs_exactly_one_action(tmp_path):
    conn = init_db(tmp_path / "roles.db")
    conn.execute(
        "INSERT INTO roles (id, name, title, icon, role, identity, "
        "communication_style, source_path, updated_at) "
        "VALUES ('r', 'n', 't', 'i', 'r', 'id', 'cs', 'p', 'now')"
    )

    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO role_menu (role_id, code, description, skill, prompt, sort_order) "
            "VALUES ('r', 'X', 'd', 's', 'p', 1)"
        )
