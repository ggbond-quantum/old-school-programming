#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:board — cross-session task pool in one markdown file.

Phase 4 L0: .osp/kanban.md is a durable, committed record (contract.md
precedent). The kanban manages task lifecycle across sessions; .osp/plan.md
keeps the session-checklist role; state.md's Current task mirrors the doing
row. Updates go through /osp-board — never hand-edit statuses. A move to
done is hard-gated: the primary document must have every - [ ] criterion
checked (legacy rows keep the Spec rule; architecture/algorithm rows require
an accepted status); a non-legacy row without a primary document is refused.
The move REFUSES with the missing items otherwise.

Exit semantics: crashes degrade to exit 0 (never break the agent flow); a
deliberate gate refusal exits 1 with a REFUSED: line.

Usage: python scripts/osp_board.py add "task text" [--spec path] [--type type]
       python scripts/osp_board.py move K1 backlog|doing|blocked|parked|done
       python scripts/osp_board.py migrate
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

STATUSES = ("backlog", "doing", "blocked", "parked", "done")
TYPES = ("feature", "bug", "refactor", "experiment", "architecture",
         "algorithm", "mvp", "legacy")
COLUMNS = ("id", "task", "type", "status", "primary_doc", "updated", "note", "parent")
OLD_COLUMNS = ("id", "task", "type", "status", "primary_doc", "updated", "note")
LEGACY_COLUMNS = ("id", "task", "status", "spec", "updated", "note")
HEADER = (
    "# Kanban — cross-session task pool",
    "",
    "> Machine-maintained by /osp-board; do not hand-edit statuses.",
    "> Statuses: backlog | doing | blocked | parked | done. A done move is gated on",
    "> the primary document's unchecked criteria (legacy rows keep the Spec rule);",
    "> a non-legacy row without a primary document is refused.",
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
    """Parse kanban content (8-column, pre-parent 7-column, or legacy 6-column)."""
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        if not s.replace("|", "").strip("-"):
            continue  # separator row
        cells = _split_cells(s)[1:]  # drop the empty cell before the leading pipe
        if cells[:len(COLUMNS)] == list(COLUMNS):
            continue  # new 8-column header row
        if cells[:len(OLD_COLUMNS)] == list(OLD_COLUMNS):
            continue  # pre-parent 7-column header row
        if cells[:len(LEGACY_COLUMNS)] == list(LEGACY_COLUMNS):
            continue  # legacy column header row
        if len(cells) == len(COLUMNS):
            row = {c: cells[i] for i, c in enumerate(COLUMNS)}
            row["type"] = row.get("type") or "legacy"
            rows.append(row)
        elif len(cells) == len(OLD_COLUMNS):
            old = {c: cells[i] for i, c in enumerate(OLD_COLUMNS)}
            rows.append({
                "id": old["id"],
                "task": old["task"],
                "type": old.get("type") or "legacy",
                "status": old["status"],
                "primary_doc": old["primary_doc"],
                "updated": old["updated"],
                "note": old["note"],
                "parent": "",
            })
        elif len(cells) == len(LEGACY_COLUMNS):
            old = {c: cells[i] for i, c in enumerate(LEGACY_COLUMNS)}
            rows.append({
                "id": old["id"],
                "task": old["task"],
                "type": "legacy",
                "status": old["status"],
                "primary_doc": old["spec"],
                "updated": old["updated"],
                "note": old["note"],
                "parent": "",
            })
    return rows


def render(rows):
    """Render row dicts back to canonical 8-column kanban content."""
    lines = list(HEADER)
    lines.append("| " + " | ".join(COLUMNS) + " |")
    lines.append("|" + "---|" * len(COLUMNS))
    for r in rows:
        normalized = {
            "id": r.get("id", ""),
            "task": r.get("task", ""),
            "type": r.get("type") or "legacy",
            "status": r.get("status", "backlog"),
            "primary_doc": r.get("primary_doc") or r.get("spec", ""),
            "updated": r.get("updated", ""),
            "note": r.get("note", ""),
            "parent": r.get("parent", ""),
        }
        cells = [str(normalized.get(c, "")).replace("|", "\\|") for c in COLUMNS]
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


def add(root, task, primary_doc="", type_="feature", parent=""):
    """Append a backlog row; returns (row, None) or (None, refusal reason)."""
    if not task.strip():
        return None, "REFUSED: empty task text"
    if type_ not in TYPES or type_ == "legacy":
        return None, ("REFUSED: unknown type %r (use %s)"
                      % (type_, " | ".join(t for t in TYPES if t != "legacy")))
    if any(char in task + (primary_doc or "") for char in "\r\n"):
        return None, "REFUSED: multiline task text or primary document path"
    parent = (parent or "").strip()
    if parent and not re.match(r"^K\d+$", parent):
        return None, "REFUSED: parent must look like K<n>"
    with _mutation_lock(root):
        rows = load(root)
        if parent and not any(r.get("id") == parent for r in rows):
            return None, "REFUSED: parent %r is not on the board" % parent
        row = {"id": next_id(rows), "task": task.strip(), "type": type_,
               "status": "backlog", "primary_doc": (primary_doc or "").strip(),
               "updated": _now(), "note": "", "parent": parent}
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


def _unaccepted_doc_items(root, doc):
    """Architecture/Algorithm docs are done when their status is accepted."""
    path = doc if os.path.isabs(doc) else os.path.join(root, doc)
    if not os.path.isfile(path):
        return ["(primary document not found: %s)" % doc]
    with open(path, encoding="utf-8") as f:
        lowered = f.read().lower()
    if "status: accepted" in lowered or "- status: accepted" in lowered:
        return []
    return ["(primary document is not accepted: %s)" % doc]


NO_PRIMARY = "(row has no primary document)"


def _done_blockers(root, row):
    primary = row.get("primary_doc") or row.get("spec") or ""
    if not primary:
        if (row.get("type") or "legacy") == "legacy":
            return []
        return [NO_PRIMARY]
    if (row.get("type") or "legacy") in ("architecture", "algorithm"):
        return _unaccepted_doc_items(root, primary)
    return _unchecked_spec_items(root, primary)


def move(root, id_, status):
    """Move a row to a status; done is hard-gated on the primary document.

    Returns (row, None) on success or (None, refusal reason) — a refused move
    never mutates the board.
    """
    if status not in STATUSES:
        return None, ("REFUSED: unknown status %r "
                      "(use backlog | doing | blocked | parked | done)" % status)
    with _mutation_lock(root):
        rows = load(root)
        row = None
        for r in rows:
            if r.get("id") == id_:
                row = r
                break
        if row is None:
            return None, "REFUSED: no task %r on the board" % id_
        if status == "done":
            missing = _done_blockers(root, row)
            if not missing:
                open_children = [r["id"] for r in rows
                                 if r.get("parent") == id_ and r.get("status") != "done"]
                if open_children:
                    return None, (
                        "REFUSED: %s has unfinished child work items: %s "
                        "(finish the children, then move the parent; never "
                        "hand-edit the board)" % (id_, ", ".join(open_children)))
            if missing == [NO_PRIMARY]:
                return None, (
                    "REFUSED: %s has no primary document; attach a "
                    "Spec/ADR/Algorithm Note before moving it to done "
                    "(legacy rows keep the old rule; never hand-edit the board)"
                    % id_)
            if missing:
                primary = row.get("primary_doc") or row.get("spec") or "(none)"
                listing = "; ".join(missing[:5]) + ("…" if len(missing) > 5 else "")
                return None, ("REFUSED: %s still has %d unchecked criterion/criteria: %s"
                              " (finish them or update the primary document, then move again;"
                              " never hand-edit the board)" % (primary, len(missing), listing))
        row["status"] = status
        row["updated"] = _now()
        save(root, rows)
    return row, None


def migrate(root):
    """Rewrite the board into the current 8-column schema (adds parent; idempotent)."""
    with _mutation_lock(root):
        rows = load(root)
        save(root, rows)
    return rows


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
        if not argv or argv[0] not in ("add", "move", "migrate", "list"):
            print("usage: osp_board.py add \"task text\" [--spec path] [--type type] "
                  "[--parent K<n>] | move K1 <status> | migrate | list")
            sys.exit(0)
        if argv[0] == "add":
            words, spec, type_, parent, i = [], "", "feature", "", 1
            while i < len(argv):
                if argv[i] == "--spec" and i + 1 < len(argv):
                    spec = argv[i + 1]
                    i += 2
                elif argv[i] == "--type" and i + 1 < len(argv):
                    type_ = argv[i + 1]
                    i += 2
                elif argv[i] == "--parent" and i + 1 < len(argv):
                    parent = argv[i + 1]
                    i += 2
                else:
                    words.append(argv[i])
                    i += 1
            row, err = add(root, " ".join(words), spec, type_, parent)
            if err:
                print(err)
                sys.exit(1)  # deliberate gate refusal
            print("added %s %r (%s, backlog)" % (row["id"], row["task"], row["type"]))
        elif argv[0] == "move":
            if len(argv) < 3:
                print("REFUSED: move needs an id and a status, e.g. move K1 doing")
                sys.exit(1)
            row, err = move(root, argv[1], argv[2])
            if err:
                print(err)
                sys.exit(1)  # deliberate gate refusal
            print("moved %s -> %s" % (row["id"], row["status"]))
        elif argv[0] == "migrate":
            rows = migrate(root)
            print("migrated %d row(s) to the 8-column schema" % len(rows))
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
