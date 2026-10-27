"""Commit requests: the only code path that writes to git.

Safety rules, enforced here rather than remembered by an agent:
- the tree is snapshotted when the request is created and re-checked on approval;
- only the listed files are staged and committed;
- nothing else runs: no push, reset, checkout, clean, or hook skip.
"""

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

PENDING = "pending"
COMMITTED = "committed"
REJECTED = "rejected"

REQUEST_COLUMNS = (
    "id, run_id, role_id, task, message, files, diff_summary, evidence, "
    "status_snapshot, content_snapshot, status, decision_note, commit_hash, "
    "created_at, decided_at"
)

BLOCKED_SUFFIXES = (".pem", ".key")
CONTENT_LIMIT = 4000


class CommitGateError(Exception):
    """A refusal the caller must show, with the HTTP status it maps to."""

    def __init__(self, detail: str, status_code: int = 409):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def _run_git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise CommitGateError(
            f"git {args[0]} failed: {result.stderr.strip()}", status_code=500
        )
    return result.stdout


def _content_entry(path: Path) -> dict:
    """Describe one file without hashing it: size plus the first bytes of text."""
    if not path.is_file():
        return {"missing": True}
    data = path.read_bytes()
    entry: dict = {"size": len(data)}
    try:
        entry["text"] = data.decode("utf-8")[:CONTENT_LIMIT]
    except UnicodeDecodeError:
        entry["text"] = None
    return entry


def snapshot(root: Path, files: list[str]) -> tuple[str, str]:
    """Return the git status and a content snapshot for exactly these paths.

    Diff-stat cannot tell two edits of the same size apart, and untracked files
    do not appear in a diff at all, so the content snapshot is what makes a
    stale request detectable.
    """
    status = _run_git(root, "status", "--porcelain", "--", *files).strip()
    content = json.dumps(
        {name: _content_entry(Path(root) / name) for name in files},
        ensure_ascii=False,
        sort_keys=True,
    )
    return status, content


def validate_files(root: Path, files: list[str]) -> list[str]:
    """Reject empty lists, escapes from the repository, and secret files."""
    if not files:
        raise CommitGateError("COMMIT_FILES_EMPTY: at least one file is required", 400)

    resolved_root = Path(root).resolve()
    checked: list[str] = []
    for name in files:
        if not name or name.startswith("-"):
            raise CommitGateError(f"BAD_FILE_PATH: '{name}'", 400)
        candidate = Path(name)
        if candidate.is_absolute() or not (resolved_root / candidate).resolve().is_relative_to(
            resolved_root
        ):
            raise CommitGateError(f"BAD_FILE_PATH: '{name}' is outside the repository", 400)
        if candidate.name == ".env" or candidate.suffix in BLOCKED_SUFFIXES:
            raise CommitGateError(f"SECRET_FILE: '{name}' is not commit-gated", 400)
        if name not in checked:
            checked.append(name)
    return checked


def _row_to_dict(row) -> dict:
    payload = dict(row)
    payload["files"] = json.loads(row["files"])
    return payload


def create_request(
    conn,
    root: Path,
    role_id: str,
    task: str,
    message: str,
    files: list[str],
    diff_summary: str = "",
    evidence: str = "",
    run_id: int | None = None,
) -> dict:
    """Store a pending request together with the tree snapshot it was made against."""
    role = conn.execute("SELECT 1 FROM roles WHERE id = ?", (role_id,)).fetchone()
    if role is None:
        raise CommitGateError(f"unknown role '{role_id}'", 404)
    if not message.strip():
        raise CommitGateError("COMMIT_MESSAGE_EMPTY: a message is required", 400)

    checked = validate_files(root, files)
    status_snapshot, content_snapshot = snapshot(root, checked)
    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    with conn:
        cursor = conn.execute(
            """
            INSERT INTO commit_requests (
                run_id, role_id, task, message, files, diff_summary, evidence,
                status_snapshot, content_snapshot, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                role_id,
                task,
                message,
                json.dumps(checked, ensure_ascii=False),
                diff_summary,
                evidence,
                status_snapshot,
                content_snapshot,
                PENDING,
                created_at,
            ),
        )

    return get_request(conn, cursor.lastrowid)


def get_request(conn, request_id: int) -> dict | None:
    row = conn.execute(
        f"SELECT {REQUEST_COLUMNS} FROM commit_requests WHERE id = ?",
        (request_id,),
    ).fetchone()
    return None if row is None else _row_to_dict(row)


def list_requests(
    conn,
    status: str | None = None,
    role_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Newest requests first, optionally filtered by status and role."""
    query = f"SELECT {REQUEST_COLUMNS} FROM commit_requests"
    clauses: list[str] = []
    params: list = []
    if status is not None:
        clauses.append("status = ?")
        params.append(status)
    if role_id is not None:
        clauses.append("role_id = ?")
        params.append(role_id)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]


def approve_request(conn, root: Path, request_id: int, note: str = "") -> dict:
    """Re-check the tree, then commit exactly the listed files."""
    request = get_request(conn, request_id)
    if request is None:
        raise CommitGateError(f"unknown request '{request_id}'", 404)
    if request["status"] != PENDING:
        raise CommitGateError(
            f"REQUEST_NOT_PENDING: status is '{request['status']}'", 409
        )

    files = request["files"]
    status_now, content_now = snapshot(root, files)
    if (status_now, content_now) != (
        request["status_snapshot"],
        request["content_snapshot"],
    ):
        raise CommitGateError(
            "TREE_CHANGED: files changed after the request was created; "
            "create a new request",
            409,
        )

    _run_git(root, "add", "--", *files)
    _run_git(root, "commit", "-m", request["message"], "--", *files)
    commit_hash = _run_git(root, "rev-parse", "HEAD").strip()
    decided_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    with conn:
        conn.execute(
            """
            UPDATE commit_requests
            SET status = ?, commit_hash = ?, decision_note = ?, decided_at = ?
            WHERE id = ?
            """,
            (COMMITTED, commit_hash, note, decided_at, request_id),
        )
    return get_request(conn, request_id)


def reject_request(conn, request_id: int, note: str = "") -> dict:
    """Mark a pending request rejected. No git command runs."""
    request = get_request(conn, request_id)
    if request is None:
        raise CommitGateError(f"unknown request '{request_id}'", 404)
    if request["status"] != PENDING:
        raise CommitGateError(
            f"REQUEST_NOT_PENDING: status is '{request['status']}'", 409
        )

    decided_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    with conn:
        conn.execute(
            """
            UPDATE commit_requests
            SET status = ?, decision_note = ?, decided_at = ?
            WHERE id = ?
            """,
            (REJECTED, note, decided_at, request_id),
        )
    return get_request(conn, request_id)
