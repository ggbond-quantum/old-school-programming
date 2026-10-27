"""Kanban board: HTTP access over the canonical .osp/kanban.md."""

from scripts import osp_board


class BoardError(Exception):
    """A refusal the caller must show, with the HTTP status it maps to."""

    def __init__(self, detail: str, status_code: int = 400):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def read_board(root) -> dict:
    """Rows plus one count per status, re-read from the file on every call."""
    rows = osp_board.load(root)
    counts = {status: 0 for status in osp_board.STATUSES}
    for row in rows:
        status = row.get("status", "")
        if status in counts:
            counts[status] += 1
    return {"rows": rows, "counts": counts}


def add_task(root, task: str, spec: str = "") -> dict:
    """Append a backlog row; an empty task is refused."""
    row, error = osp_board.add(root, task, spec)
    if error:
        raise BoardError(error)
    return row


def move_task(root, id_: str, status: str) -> dict:
    """Move one row; a done move stays gated on the Spec's unchecked criteria."""
    if status not in osp_board.STATUSES:
        raise BoardError(
            "REFUSED: unknown status %r (use backlog | doing | blocked | done)" % status
        )
    known_ids = {row.get("id") for row in osp_board.load(root)}
    if id_ not in known_ids:
        raise BoardError("REFUSED: no task %r on the board" % id_, 404)
    row, error = osp_board.move(root, id_, status)
    if error:
        raise BoardError(error, 409)
    return row
