#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:board — cross-session task pool in one markdown file.

Phase 4 L0: .osp/kanban.md is a durable, committed record (contract.md
precedent). The kanban manages task lifecycle across sessions; .osp/plan.md
keeps the session-checklist role; state.md's Current task mirrors the doing
row. Updates go through /osp-board — never hand-edit statuses. A move to
done is hard-gated: the row's Spec must have every - [ ] criterion checked
(the move REFUSES with the missing items otherwise).

Exit semantics: crashes degrade to exit 0 (never break the agent flow); a
deliberate gate refusal exits 1 with a REFUSED: line.

Usage: python scripts/osp_board.py add "task text" [--spec path]
       python scripts/osp_board.py move K1 backlog|doing|blocked|done
       python scripts/osp_board.py list [--json]
"""

import io
import json
import os
import re
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime

if os.name == "nt":
    import msvcrt
else:
    import fcntl

STATUSES = ("backlog", "doing", "blocked", "done")
COLUMNS = ("id", "task", "status", "spec", "updated", "note")
HEADER = (
    "# Kanban — cross-session task pool",
    "",
    "> Machine-maintained by /osp-board; do not hand-edit statuses.",
    "> Statuses: backlog | doing | blocked | done. A done move is gated on its",
    "> Spec having every - [ ] criterion checked.",
    "",
)


def _split_cells(line):
    """Split a table row on unescaped pipes; unescape \\| back to |."""
    cells, cur, i = [], "", 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"
            i += 2
        elif line[i] == "|":
            cells.append(cur)
            cur = ""
            i += 1
        else:
            cur += line[i]
            i += 1
    if cur.strip():
        cells.append(cur)
    return [c.strip() for c in cells]


def parse_kanban(text):
    """Parse kanban file content into a list of row dicts (one per task)."""
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        if not s.replace("|", "").strip("-"):
            continue  # separator row
        cells = _split_cells(s)[1:]  # drop the empty cell before the leading pipe
        if cells[:len(COLUMNS)] == list(COLUMNS):
            continue  # column header row
        if len(cells) != len(COLUMNS):
            continue  # not a data row
        rows.append({c: cells[i] for i, c in enumerate(COLUMNS)})
    return rows


def render(rows):
    """Render row dicts back to canonical kanban file content."""
    lines = list(HEADER)
    lines.append("| " + " | ".join(COLUMNS) + " |")
    lines.append("|" + "---|" * len(COLUMNS))
    for r in rows:
        cells = [str(r.get(c, "")).replace("|", "\\|") for c in COLUMNS]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def board_path(root):
    """The kanban lives at .osp/kanban.md — a durable, committed record."""
    return os.path.join(root, ".osp", "kanban.md")


def load(root):
    """Parse the board file into rows (missing file -> empty board)."""
    path = board_path(root)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        return parse_kanban(f.read())


def save(root, rows):
    """Write rows back by atomically replacing the board file."""
    directory = os.path.join(root, ".osp")
    os.makedirs(directory, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".kanban-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(render(rows))
        os.replace(temp, board_path(root))
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


@contextmanager
def _mutation_lock(root):
    """Serialize board read-modify-write across threads and processes."""
    directory = os.path.join(root, ".osp")
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "kanban.lock"), "a+b") as lock:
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


def _now():
    return datetime.now().isoformat(timespec="seconds")


def next_id(rows):
    """K1..Kn: max existing numeric suffix + 1 (hand deletions tolerated)."""
    max_n = 0
    for r in rows:
        m = re.match(r"^K(\d+)$", r.get("id", ""))
        if m:
            max_n = max(max_n, int(m.group(1)))
    return "K%d" % (max_n + 1)


def add(root, task, spec=""):
    """Append a backlog row; returns (row, None) or (None, refusal reason)."""
    if not task.strip():
        return None, "REFUSED: empty task text"
    if any(char in task + (spec or "") for char in "\r\n"):
        return None, "REFUSED: multiline task text or spec path"
    with _mutation_lock(root):
        rows = load(root)
        row = {"id": next_id(rows), "task": task.strip(), "status": "backlog",
               "spec": (spec or "").strip(), "updated": _now(), "note": ""}
        rows.append(row)
        save(root, rows)
    return row, None


def _unchecked_spec_items(root, spec):
    """Collect unchecked '- [ ]' criteria from a Spec file (never raises)."""
    path = spec if os.path.isabs(spec) else os.path.join(root, spec)
    if not os.path.isfile(path):
        return ["(spec file not found: %s)" % spec]
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("- [ ]"):
                item = s[5:].strip()
                if item and item != "…":
                    items.append(item)
    return items


def move(root, id_, status):
    """Move a row to a status; done is hard-gated on the row's Spec criteria.

    Returns (row, None) on success or (None, refusal reason) — a refused move
    never mutates the board.
    """
    if status not in STATUSES:
        return None, ("REFUSED: unknown status %r "
                      "(use backlog | doing | blocked | done)" % status)
    with _mutation_lock(root):
        rows = load(root)
        row = None
        for r in rows:
            if r.get("id") == id_:
                row = r
                break
        if row is None:
            return None, "REFUSED: no task %r on the board" % id_
        if status == "done" and row.get("spec"):
            missing = _unchecked_spec_items(root, row["spec"])
            if missing:
                listing = "; ".join(missing[:5]) + ("…" if len(missing) > 5 else "")
                return None, ("REFUSED: %s still has %d unchecked criterion/criteria: %s"
                              " (finish them or update the Spec, then move again;"
                              " never hand-edit the board)" % (row["spec"], len(missing), listing))
        row["status"] = status
        row["updated"] = _now()
        save(root, rows)
    return row, None


def _counts_line(rows):
    """One honest count per status, e.g. 'backlog 1 · doing 0 · blocked 0 · done 0'."""
    counts = {s: 0 for s in STATUSES}
    for r in rows:
        counts[r.get("status", "?")] = counts.get(r.get("status", "?"), 0) + 1
    return " · ".join("%s %d" % (s, n) for s, n in counts.items())


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    try:
        root = os.environ.get("TRAE_PROJECT_DIR") or os.getcwd()
        argv = sys.argv[1:]
        if not argv or argv[0] not in ("add", "move", "list"):
            print("usage: osp_board.py add \"task text\" [--spec path] | move K1 <status> | list")
            sys.exit(0)
        if argv[0] == "add":
            words, spec, i = [], "", 1
            while i < len(argv):
                if argv[i] == "--spec" and i + 1 < len(argv):
                    spec = argv[i + 1]
                    i += 2
                else:
                    words.append(argv[i])
                    i += 1
            row, err = add(root, " ".join(words), spec)
            if err:
                print(err)
                sys.exit(1)  # deliberate gate refusal
            print("added %s %r (backlog)" % (row["id"], row["task"]))
        elif argv[0] == "move":
            if len(argv) < 3:
                print("REFUSED: move needs an id and a status, e.g. move K1 doing")
                sys.exit(1)
            row, err = move(root, argv[1], argv[2])
            if err:
                print(err)
                sys.exit(1)  # deliberate gate refusal
            print("moved %s -> %s" % (row["id"], row["status"]))
        elif argv[0] == "list":
            rows = load(root)
            if "--json" in argv[1:]:
                counts = {s: 0 for s in STATUSES}
                for r in rows:
                    counts[r.get("status", "?")] = counts.get(r.get("status", "?"), 0) + 1
                print(json.dumps({"rows": rows, "counts": counts}, ensure_ascii=False))
                sys.exit(0)
            if not rows:
                print("Kanban is empty — no tasks yet "
                      '(add one: python scripts/osp_board.py add "task text")')
                sys.exit(0)
            print(render(rows), end="")
            print(_counts_line(rows))
    except SystemExit:
        raise
    except Exception as e:
        # Honest degradation: the board never breaks the agent flow
        print("board degraded: %s" % e)
    sys.exit(0)


if __name__ == "__main__":
    main()
