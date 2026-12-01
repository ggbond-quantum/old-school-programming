"""SQLite storage for the role server.

The database is a rebuildable index plus the operational record. Schema
creation is idempotent: running it twice changes nothing.
"""

import os
import sqlite3
from pathlib import Path

DEFAULT_DB_FILE = ".osp/roles.db"

EXPECTED_TABLES = {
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

DDL = """
CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    title TEXT NOT NULL,
    icon TEXT NOT NULL,
    role TEXT NOT NULL,
    identity TEXT NOT NULL,
    communication_style TEXT NOT NULL,
    principles TEXT NOT NULL DEFAULT '[]',
    activation_prepend TEXT NOT NULL DEFAULT '[]',
    activation_append TEXT NOT NULL DEFAULT '[]',
    persistent_facts TEXT NOT NULL DEFAULT '[]',
    source_path TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS role_menu (
    role_id TEXT NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    code TEXT NOT NULL,
    description TEXT NOT NULL,
    skill TEXT,
    prompt TEXT,
    capability TEXT,
    sort_order INTEGER NOT NULL,
    PRIMARY KEY (role_id, code),
    CHECK ((skill IS NOT NULL) + (prompt IS NOT NULL) + (capability IS NOT NULL) = 1)
);

CREATE TABLE IF NOT EXISTS workflow_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    roles TEXT NOT NULL DEFAULT '[]',
    started_at TEXT NOT NULL,
    ended_at TEXT,
    server_started INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'running'
);

CREATE TABLE IF NOT EXISTS worklogs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id TEXT NOT NULL REFERENCES roles(id),
    date TEXT NOT NULL,
    summary TEXT NOT NULL,
    files TEXT NOT NULL DEFAULT '[]',
    commit_hash TEXT,
    run_id INTEGER REFERENCES workflow_runs(id),
    session TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS commit_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER REFERENCES workflow_runs(id),
    role_id TEXT NOT NULL REFERENCES roles(id),
    task TEXT NOT NULL,
    message TEXT NOT NULL,
    files TEXT NOT NULL,
    diff_summary TEXT NOT NULL DEFAULT '',
    evidence TEXT NOT NULL DEFAULT '',
    session TEXT NOT NULL DEFAULT '',
    status_snapshot TEXT NOT NULL,
    content_snapshot TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    decision_note TEXT,
    commit_hash TEXT,
    created_at TEXT NOT NULL,
    decided_at TEXT
);

CREATE TABLE IF NOT EXISTS role_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event TEXT NOT NULL CHECK (event IN ('id_rename', 'merge')),
    old_id TEXT NOT NULL,
    new_id TEXT NOT NULL,
    at TEXT NOT NULL,
    run_id INTEGER REFERENCES workflow_runs(id)
);

CREATE TABLE IF NOT EXISTS graph_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    generated_at TEXT NOT NULL,
    source TEXT NOT NULL,
    node_count INTEGER NOT NULL,
    edge_count INTEGER NOT NULL,
    isolated_count INTEGER NOT NULL DEFAULT 0,
    receipt TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS modules (
    snapshot_id INTEGER NOT NULL REFERENCES graph_snapshots(id) ON DELETE CASCADE,
    module TEXT NOT NULL,
    purpose TEXT NOT NULL DEFAULT '',
    community INTEGER,
    rank REAL NOT NULL DEFAULT 0,
    degree INTEGER NOT NULL DEFAULT 0,
    isolated INTEGER NOT NULL DEFAULT 0,
    path TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (snapshot_id, module)
);

CREATE TABLE IF NOT EXISTS module_edges (
    snapshot_id INTEGER NOT NULL REFERENCES graph_snapshots(id) ON DELETE CASCADE,
    source TEXT NOT NULL,
    target TEXT NOT NULL,
    PRIMARY KEY (snapshot_id, source, target)
);
"""


def resolve_db_path(path: Path | str | None = None) -> Path:
    """Return the database file, honouring ``OSP_ROLE_DB`` when no path is given."""
    if path is not None:
        return Path(path)
    return Path(os.environ.get("OSP_ROLE_DB", DEFAULT_DB_FILE))


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    """Open a connection with foreign keys on, WAL mode, and row access by name."""
    db_file = resolve_db_path(path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_file, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db(path: Path | str | None = None) -> sqlite3.Connection:
    """Create the schema if it is missing and return an open connection."""
    conn = connect(path)
    conn.executescript(DDL)
    role_columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(roles)")
    }
    if "active" not in role_columns:
        conn.execute("ALTER TABLE roles ADD COLUMN active INTEGER NOT NULL DEFAULT 1")
    for table in ("worklogs", "commit_requests"):
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
        if "session" not in columns:
            conn.execute(
                f"ALTER TABLE {table} ADD COLUMN session TEXT NOT NULL DEFAULT ''"
            )
    conn.commit()
    return conn
