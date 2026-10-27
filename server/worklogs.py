"""Work log rows and the append-only JSONL ledger."""

import json
from datetime import date, datetime, timezone
from pathlib import Path

LOG_COLUMNS = "id, role_id, date, summary, files, commit_hash, run_id, created_at"


def _row_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "role_id": row["role_id"],
        "date": row["date"],
        "summary": row["summary"],
        "files": json.loads(row["files"]),
        "commit_hash": row["commit_hash"],
        "run_id": row["run_id"],
        "created_at": row["created_at"],
    }


def ledger_path(root: Path, role_id: str) -> Path:
    """Return the committed ledger path for one role."""
    return Path(root) / ".osp" / "roles" / role_id / "worklog.jsonl"


def add_worklog(
    conn,
    root: Path,
    role_id: str,
    summary: str,
    files: list[str] | None = None,
    log_date: str | None = None,
    commit_hash: str | None = None,
    run_id: int | None = None,
) -> dict | None:
    """Insert one log row and append one line to the role's JSONL ledger.

    Returns ``None`` when the role is unknown. If the ledger write fails the
    caller sees the error; the database row stays as the record of the attempt.
    """
    role = conn.execute("SELECT 1 FROM roles WHERE id = ?", (role_id,)).fetchone()
    if role is None:
        return None

    files = files or []
    log_date = log_date or date.today().isoformat()
    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    with conn:
        cursor = conn.execute(
            """
            INSERT INTO worklogs (
                role_id, date, summary, files, commit_hash, run_id, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                role_id,
                log_date,
                summary,
                json.dumps(files, ensure_ascii=False),
                commit_hash,
                run_id,
                created_at,
            ),
        )

    row = conn.execute(
        f"SELECT {LOG_COLUMNS} FROM worklogs WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()

    record = {
        "date": log_date,
        "summary": summary,
        "files": files,
        "commit_hash": commit_hash,
        "run_id": run_id,
    }
    path = ledger_path(root, role_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    return _row_to_dict(row)


def list_worklogs(
    conn, role_id: str | None = None, limit: int = 50, offset: int = 0
) -> list[dict]:
    """Return logs newest first, optionally filtered to one role."""
    query = f"SELECT {LOG_COLUMNS} FROM worklogs"
    params: list = []
    if role_id is not None:
        query += " WHERE role_id = ?"
        params.append(role_id)
    query += " ORDER BY date DESC, id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]
