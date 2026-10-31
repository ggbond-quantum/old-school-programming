"""Commit requests: the only code path that writes to git.

Safety rules, enforced here rather than remembered by an agent:
- the tree is snapshotted when the request is created and re-checked on approval;
- only the listed files are staged and committed;
- nothing else runs: no push, reset, checkout, clean, or hook skip.
"""

import hashlib
import json
import os
import subprocess
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path

PENDING = "pending"
APPROVING = "approving"
COMMITTED = "committed"
REJECTED = "rejected"

REQUEST_COLUMNS = (
    "id, run_id, role_id, task, message, files, diff_summary, evidence, "
    "status_snapshot, content_snapshot, status, decision_note, commit_hash, "
    "created_at, decided_at"
)

BLOCKED_SUFFIXES = (".pem", ".key")

_REPOSITORY_LOCKS: dict[str, threading.Lock] = {}
_REPOSITORY_LOCKS_GUARD = threading.Lock()


class CommitGateError(Exception):
    """A refusal the caller must show, with the HTTP status it maps to."""

    def __init__(self, detail: str, status_code: int = 409):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def _repository_lock(root: Path) -> threading.Lock:
    key = os.path.normcase(str(Path(root).resolve()))
    with _REPOSITORY_LOCKS_GUARD:
        return _REPOSITORY_LOCKS.setdefault(key, threading.Lock())


def _run_git(
    root: Path,
    *args: str,
    input_data: bytes | None = None,
    index_file: Path | None = None,
    binary: bool = False,
) -> str | bytes:
    env = None
    if index_file is not None:
        env = os.environ.copy()
        env["GIT_INDEX_FILE"] = str(index_file)
    result = subprocess.run(
        ["git", *args],
        cwd=str(root),
        input=input_data,
        capture_output=True,
        env=env,
    )
    stdout = result.stdout if binary else result.stdout.decode("utf-8", errors="replace")
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace")
        raise CommitGateError(
            f"git {args[0]} failed: {stderr.strip()}", status_code=500
        )
    return stdout


def _content_entry(path: Path) -> dict:
    """Describe one file by size and a hash of its complete contents."""
    if path.is_dir():
        raise CommitGateError(f"BAD_FILE_PATH: '{path.name}' is a directory", 400)
    if not path.is_file():
        return {"missing": True}
    data = path.read_bytes()
    return {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def _staged_entry(root: Path, name: str, index_file: Path | None = None) -> dict:
    output = _run_git(
        root, "ls-files", "--stage", "-z", "--", name, index_file=index_file
    )
    records = [record for record in output.split("\0") if record]
    if not records:
        return {"missing": True}
    if len(records) != 1:
        raise CommitGateError(f"TREE_CHANGED: '{name}' has unresolved index entries")
    metadata, _ = records[0].split("\t", 1)
    mode, blob, stage = metadata.split(" ")
    if stage != "0":
        raise CommitGateError(f"TREE_CHANGED: '{name}' has unresolved index entries")
    return {"mode": mode, "blob": blob}


def snapshot(root: Path, files: list[str]) -> tuple[str, str]:
    """Return the git status and exact worktree/index snapshots for these paths."""
    status = _run_git(root, "status", "--porcelain", "--", *files).strip()
    entries = {}
    for name in files:
        entry = _content_entry(Path(root) / name)
        entry["staged"] = _staged_entry(root, name)
        entries[name] = entry
    content = json.dumps(entries, ensure_ascii=False, sort_keys=True)
    return status, content


def _expected_staged_entry(root: Path, name: str, approved: dict) -> dict:
    if approved.get("missing"):
        return {"missing": True}
    data = (Path(root) / name).read_bytes()
    actual = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if actual != {key: approved[key] for key in actual}:
        raise CommitGateError(
            "TREE_CHANGED: files changed after the request was created; "
            "create a new request",
            409,
        )
    blob = _run_git(
        root,
        "hash-object",
        "--stdin",
        f"--path={name}",
        input_data=data,
    ).strip()
    return {"blob": blob}


def _update_real_index(root: Path, name: str, entry: dict) -> None:
    if entry.get("missing"):
        _run_git(root, "update-index", "--force-remove", "--", name)
    else:
        _run_git(
            root,
            "update-index",
            "--add",
            "--cacheinfo",
            f"{entry['mode']},{entry['blob']},{name}",
        )


def _commit_message(request_id: int, message: str) -> str:
    return f"{message}\n\nOSP-Request: {request_id}"


def _commit_approved_blobs(
    root: Path, files: list[str], content_snapshot: str, message: str, request_id: int
) -> None:
    approved = json.loads(content_snapshot)
    expected = {
        name: _expected_staged_entry(root, name, approved[name]) for name in files
    }
    with tempfile.TemporaryDirectory(prefix="osp-commit-") as directory:
        index_file = Path(directory) / "index"
        _run_git(root, "read-tree", "HEAD", index_file=index_file)
        _run_git(root, "add", "--", *files, index_file=index_file)
        for name in files:
            staged = _staged_entry(root, name, index_file)
            wanted = expected[name]
            if staged.get("missing", False) != wanted.get("missing", False) or (
                not staged.get("missing") and staged["blob"] != wanted["blob"]
            ):
                raise CommitGateError(
                    "TREE_CHANGED: staged blobs differ from the approved content",
                    409,
                )
            _update_real_index(root, name, staged)
        _run_git(
            root,
            "commit",
            "-m",
            _commit_message(request_id, message),
            index_file=index_file,
        )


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
    if run_id is not None:
        run = conn.execute(
            "SELECT 1 FROM workflow_runs WHERE id = ?", (run_id,)
        ).fetchone()
        if run is None:
            raise CommitGateError(f"unknown run '{run_id}'", 404)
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


def _claim_request(conn, request_id: int, status: str, note: str) -> None:
    decided_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    with conn:
        cursor = conn.execute(
            """
            UPDATE commit_requests
            SET status = ?, decision_note = ?, decided_at = ?
            WHERE id = ? AND status = ?
            """,
            (status, note, decided_at, request_id, PENDING),
        )
    if cursor.rowcount != 1:
        request = get_request(conn, request_id)
        raise CommitGateError(
            f"REQUEST_NOT_PENDING: status is '{request['status']}'", 409
        )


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


def _finalize_approval(conn, request_id: int, commit_hash: str) -> None:
    with conn:
        cursor = conn.execute(
            """
            UPDATE commit_requests SET status = ?, commit_hash = ?
            WHERE id = ? AND status = ?
            """,
            (COMMITTED, commit_hash, request_id, APPROVING),
        )
    if cursor.rowcount != 1:
        request = get_request(conn, request_id)
        raise CommitGateError(
            f"REQUEST_NOT_PENDING: status is '{request['status']}'", 409
        )


def _recovery_mismatch() -> None:
    raise CommitGateError(
        "COMMIT_RECOVERY_MISMATCH: HEAD does not match this request", 409
    )


def _recover_approval(conn, root: Path, request: dict) -> dict:
    request_id = request["id"]
    message = _run_git(root, "log", "-1", "--format=%B", "HEAD")
    if message.strip() != _commit_message(request_id, request["message"]).strip():
        _recovery_mismatch()
    parents = _run_git(root, "rev-list", "--parents", "-n", "1", "HEAD").split()
    if len(parents) != 2:
        _recovery_mismatch()
    changed = _run_git(
        root, "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-z", "HEAD"
    )
    changed_files = [name for name in changed.split("\0") if name]
    if set(changed_files) != set(request["files"]) or len(changed_files) != len(request["files"]):
        _recovery_mismatch()

    approved = json.loads(request["content_snapshot"])
    for name in request["files"]:
        entry = approved[name]
        tree_entry = _run_git(root, "ls-tree", "-z", "HEAD", "--", name)
        if entry.get("missing"):
            if tree_entry:
                _recovery_mismatch()
            continue
        if not tree_entry:
            _recovery_mismatch()
        data = _run_git(
            root,
            "cat-file",
            "--filters",
            f"--path={name}",
            f"HEAD:{name}",
            binary=True,
        )
        if len(data) != entry["size"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            _recovery_mismatch()

    commit_hash = parents[0]
    _finalize_approval(conn, request_id, commit_hash)
    return get_request(conn, request_id)


def approve_request(conn, root: Path, request_id: int, note: str = "") -> dict:
    """Commit only the verified staged blobs while holding the repository lock."""
    with _repository_lock(root):
        request = get_request(conn, request_id)
        if request is None:
            raise CommitGateError(f"unknown request '{request_id}'", 404)
        if request["status"] == APPROVING:
            return _recover_approval(conn, root, request)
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

        _claim_request(conn, request_id, APPROVING, note)
        try:
            _commit_approved_blobs(
                root, files, request["content_snapshot"], request["message"], request_id
            )
        except Exception:
            with conn:
                conn.execute(
                    """
                    UPDATE commit_requests
                    SET status = ?, decision_note = NULL, decided_at = NULL
                    WHERE id = ? AND status = ?
                    """,
                    (PENDING, request_id, APPROVING),
                )
            raise
        commit_hash = _run_git(root, "rev-parse", "HEAD").strip()
        _finalize_approval(conn, request_id, commit_hash)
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

    _claim_request(conn, request_id, REJECTED, note)
    return get_request(conn, request_id)
