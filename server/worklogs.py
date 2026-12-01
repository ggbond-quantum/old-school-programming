"""Work log rows and the append-only JSONL ledger."""

import json
import os
import time
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl

LOG_COLUMNS = "id, role_id, date, summary, files, commit_hash, run_id, session, created_at"


def _row_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "role_id": row["role_id"],
        "date": row["date"],
        "summary": row["summary"],
        "files": json.loads(row["files"]),
        "commit_hash": row["commit_hash"],
        "run_id": row["run_id"],
        "session": row["session"],
        "created_at": row["created_at"],
    }


def ledger_path(root: Path, role_id: str) -> Path:
    """Return the committed ledger path for one role."""
    return Path(root) / ".osp" / "roles" / role_id / "worklog.jsonl"


@contextmanager
def _ledger_lock(path: Path):
    """Serialize one role's ledger writes across threads and processes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_name("worklog.lock").open("a+b") as lock:
        lock.seek(0, os.SEEK_END)
        if lock.tell() == 0:
            lock.write(b"\0")
            lock.flush()
        lock.seek(0)
        if os.name == "nt":
            while True:
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    time.sleep(0.05)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def add_worklog(
    conn,
    root: Path,
    role_id: str,
    summary: str,
    files: list[str] | None = None,
    log_date: str | None = None,
    commit_hash: str | None = None,
    session: str | None = None,
) -> dict | None:
    """Insert one log row and append one line to the role's JSONL ledger.

    Returns ``None`` when the role is unknown. Failures before persistence
    restore both stores; an already-committed row is returned as success.
    """
    role = conn.execute("SELECT 1 FROM roles WHERE id = ?", (role_id,)).fetchone()
    if role is None:
        return None

    files = files or []
    log_date = log_date or date.today().isoformat()
    session = (session or "").strip()
    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    record = {
        "date": log_date,
        "summary": summary,
        "files": files,
        "commit_hash": commit_hash,
        "run_id": None,
        "session": session,
    }
    path = ledger_path(root, role_id)
    with _ledger_lock(path):
        ledger_existed = path.exists()
        path.touch(exist_ok=True)
        original_size = path.stat().st_size
        row = None
        try:
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO worklogs (
                        role_id, date, summary, files, commit_hash, session, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        role_id,
                        log_date,
                        summary,
                        json.dumps(files, ensure_ascii=False),
                        commit_hash,
                        session,
                        created_at,
                    ),
                )
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                row = conn.execute(
                    f"SELECT {LOG_COLUMNS} FROM worklogs WHERE id = ?",
                    (cursor.lastrowid,),
                ).fetchone()
        except Exception:
            if row is not None and not conn.in_transaction:
                committed_row = conn.execute(
                    f"SELECT {LOG_COLUMNS} FROM worklogs WHERE id = ?",
                    (cursor.lastrowid,),
                ).fetchone()
                if committed_row is not None:
                    return _row_to_dict(committed_row)
            conn.rollback()
            with path.open("r+b") as handle:
                handle.truncate(original_size)
            if not ledger_existed:
                path.unlink()
            raise

        return _row_to_dict(row)


def list_worklogs(
    conn,
    role_id: str | None = None,
    session: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Return logs newest first, optionally filtered to one role or session."""
    query = f"SELECT {LOG_COLUMNS} FROM worklogs"
    clauses: list[str] = []
    params: list = []
    if role_id is not None:
        clauses.append("role_id = ?")
        params.append(role_id)
    if session is not None:
        clauses.append("session = ?")
        params.append(session)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY date DESC, id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]
