"""Workflow runs: one row per /osp-workflow dispatch."""

import json
from datetime import datetime, timezone

RUN_COLUMNS = "id, task, roles, started_at, ended_at, server_started, status"
TERMINAL_STATUSES = ("completed", "failed", "blocked")


class RunError(Exception):
    """A refusal the caller must show, with the HTTP status it maps to."""

    def __init__(self, detail: str, status_code: int = 400):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _row_to_dict(row) -> dict:
    payload = dict(row)
    payload["roles"] = json.loads(row["roles"])
    payload["server_started"] = bool(row["server_started"])
    return payload


def get_run(conn, run_id: int) -> dict | None:
    row = conn.execute(
        f"SELECT {RUN_COLUMNS} FROM workflow_runs WHERE id = ?", (run_id,)
    ).fetchone()
    return None if row is None else _row_to_dict(row)


def create_run(
    conn, task: str, roles: list[str], server_started: bool = False
) -> dict:
    """Start a run. Every role must already be indexed."""
    task = task.strip()
    if not task:
        raise RunError("RUN_TASK_EMPTY: a task description is required")
    roles = [role for role in roles if role]
    if not roles:
        raise RunError("RUN_ROLES_EMPTY: at least one role id is required")
    for role_id in roles:
        if (
            conn.execute(
                "SELECT 1 FROM roles WHERE id = ? AND active = 1", (role_id,)
            ).fetchone()
            is None
        ):
            raise RunError(f"unknown role '{role_id}'", 404)

    with conn:
        cursor = conn.execute(
            """
            INSERT INTO workflow_runs (task, roles, started_at, server_started, status)
            VALUES (?, ?, ?, ?, 'running')
            """,
            (task, json.dumps(roles, ensure_ascii=False), _now(), int(server_started)),
        )
    return get_run(conn, cursor.lastrowid)


def list_runs(conn, limit: int = 50, offset: int = 0) -> list[dict]:
    """Newest runs first."""
    rows = conn.execute(
        f"""
        SELECT {RUN_COLUMNS} FROM workflow_runs
        ORDER BY id DESC LIMIT ? OFFSET ?
        """,
        (limit, offset),
    ).fetchall()
    return [_row_to_dict(row) for row in rows]


def close_run(conn, run_id: int, status: str = "completed") -> dict:
    """Finish a running run with a terminal status."""
    if status not in TERMINAL_STATUSES:
        raise RunError(
            f"BAD_RUN_STATUS: '{status}' is not one of {', '.join(TERMINAL_STATUSES)}"
        )
    run = get_run(conn, run_id)
    if run is None:
        raise RunError(f"unknown run '{run_id}'", 404)
    if run["status"] != "running":
        raise RunError(f"RUN_ALREADY_CLOSED: status is '{run['status']}'", 409)

    with conn:
        cursor = conn.execute(
            """
            UPDATE workflow_runs SET ended_at = ?, status = ?
            WHERE id = ? AND status = 'running'
            """,
            (_now(), status, run_id),
        )
    if cursor.rowcount != 1:
        run = get_run(conn, run_id)
        raise RunError(f"RUN_ALREADY_CLOSED: status is '{run['status']}'", 409)
    return get_run(conn, run_id)
