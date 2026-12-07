#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:trigger — normalize external events and route them on the fast path.

Triggers are the Proactive input. An external adapter (chat, IM, GitHub, CI,
cron) calls `ingest`; the AM drains the queue at SessionStart, dispatch, and
checkpoints. The script never talks to a worker or a channel, never edits source
files, and never writes the inbox or the board.

A thread groups events for one work item or one external thread (a PR, an IM
topic, a CI run). Workers are subscribed to their work item's thread through the
bounded brief; the AM routes unassigned threads.

Usage:
  python scripts/osp_trigger.py ingest --source ci --channel ci/log \
      --thread pr:owner/repo#12 --item K41 --kind failure \
      --summary "pytest failed" --payload ci/123 --json
  python scripts/osp_trigger.py list [--status new] [--route am] [--item K41]
      [--thread ...] [--limit 20] [--json]
  python scripts/osp_trigger.py ack --id T1 [--ticket D12] [--drop] [--json]
  python scripts/osp_trigger.py thread --thread pr:owner/repo#12 [--limit 10] [--json]
  python scripts/osp_trigger.py count

Exit semantics: a valid ingest/list/ack/thread exits 0; an invalid source,
kind, or unknown trigger exits 1 with a REFUSED: line.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

try:
    from scripts import osp_board
except ImportError:  # direct execution: python scripts/osp_trigger.py
    import osp_board

if os.name == "nt":
    import msvcrt
else:
    import fcntl

SOURCES = ("ci", "github", "im", "chat", "cron", "orca", "manual")
KINDS = ("failure", "comment", "question", "instruction", "reminder", "status")
ROUTES = ("worker", "am", "ticket", "drop")
SUMMARY_MAX = 300


def _now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def triggers_path(root):
    return Path(root) / ".osp" / "triggers.jsonl"


def _read_events(root):
    path = triggers_path(root)
    events = []
    if not path.is_file():
        return events
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            record = json.loads(raw)
        except ValueError:
            continue
        if isinstance(record, dict):
            events.append(record)
    return events


def _append_event(root, record):
    path = triggers_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


@contextmanager
def _append_lock(root):
    """Serialize trigger appends across threads and processes."""
    directory = Path(root) / ".osp"
    directory.mkdir(parents=True, exist_ok=True)
    with open(directory / "triggers.lock", "a+b") as lock:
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


def fold(events):
    """Current trigger state: the last event per id."""
    folded = {}
    for event in events:
        trigger_id = event.get("id")
        if not trigger_id:
            continue
        record = folded.setdefault(trigger_id, {})
        record.update(event)
    return folded


def _next_id(events):
    max_n = 0
    for event in events:
        match = re.match(r"^T(\d+)$", event.get("id", ""))
        if match:
            max_n = max(max_n, int(match.group(1)))
    return "T%d" % (max_n + 1)


def _external_id(source, external_id):
    digest = hashlib.sha1(("%s:%s" % (source, external_id)).encode("utf-8")).hexdigest()
    return "T-" + digest[:8]


def _board_status(root, item):
    if not item:
        return None
    for row in osp_board.load(root):
        if row.get("id") == item:
            return row.get("status")
    return None


def _route(root, item, human_required):
    if human_required:
        return "ticket", "human-required"
    if not item:
        return "am", "no-item"
    status = _board_status(root, item)
    if status is None:
        return "am", "item-unknown"
    if status != "doing":
        return "am", "item-not-doing"
    return "worker", "item-doing"


def ingest(root, source, channel, thread, item, kind, summary, payload="",
           human_required=False, external_id="", trigger_id="", dry_run=False):
    """Normalize one trigger, apply the fast path, and append it.

    Returns (record, error). A duplicate external id returns the existing
    record with `duplicate: true` and writes nothing.
    """
    source = (source or "").strip()
    kind = (kind or "").strip()
    summary = (summary or "").strip()
    if source not in SOURCES:
        return None, "REFUSED: unknown source %r (use %s)" % (
            source, " | ".join(SOURCES))
    if kind not in KINDS:
        return None, "REFUSED: unknown kind %r (use %s)" % (
            kind, " | ".join(KINDS))
    if not summary:
        return None, "REFUSED: empty summary"
    summary = " ".join(summary.split())[:SUMMARY_MAX]
    item = (item or "").strip()
    channel = (channel or "").strip()
    thread = (thread or "").strip() or item or channel
    external_id = (external_id or "").strip()

    with _append_lock(root):
        events = _read_events(root)
        folded = fold(events)
        if external_id:
            for event in events:
                if (event.get("event") == "ingest"
                        and event.get("source") == source
                        and event.get("external_id") == external_id):
                    duplicate = dict(folded.get(event.get("id"), event))
                    duplicate["duplicate"] = True
                    return duplicate, None
        route, reason = _route(root, item, human_required)
        record = {
            "ts": _now(),
            "event": "ingest",
            "id": (trigger_id or "").strip()
            or (_external_id(source, external_id) if external_id else _next_id(events)),
            "source": source,
            "channel": channel,
            "thread": thread,
            "item": item,
            "kind": kind,
            "summary": summary,
            "payload": (payload or "").strip(),
            "human_required": bool(human_required),
            "external_id": external_id,
            "route": route,
            "status": "new",
            "reason": reason,
        }
        if not dry_run:
            _append_event(root, record)
    return record, None


def list_triggers(root, status="new", route="", item="", thread="", limit=20):
    """Fold triggers and return the newest matches, newest last."""
    folded = fold(_read_events(root))
    records = []
    for record in folded.values():
        if status and status != "all" and record.get("status") != status:
            continue
        if route and record.get("route") != route:
            continue
        if item and record.get("item") != item:
            continue
        if thread and record.get("thread") != thread:
            continue
        records.append(record)
    records.sort(key=lambda record: record.get("ts", ""))
    return records[-limit:] if limit else records


def ack(root, trigger_id, ticket="", note="", drop=False):
    """Mark a trigger handled (acked) or dropped."""
    with _append_lock(root):
        folded = fold(_read_events(root))
        if trigger_id not in folded:
            return None, "REFUSED: unknown trigger %r" % trigger_id
        record = {
            "ts": _now(),
            "event": "ack",
            "id": trigger_id,
            "status": "dropped" if drop else "acked",
            "ticket": (ticket or "").strip(),
            "note": (note or "").strip(),
        }
        _append_event(root, record)
    return record, None


def thread_events(root, thread, limit=10):
    """Ingest events for one thread, oldest to newest, last `limit`."""
    events = [
        event for event in _read_events(root)
        if event.get("event") == "ingest" and event.get("thread") == thread
    ]
    events.sort(key=lambda event: event.get("ts", ""))
    return events[-limit:] if limit else events


def pending_count(root):
    """New triggers that still need an agent decision."""
    return sum(
        1 for record in fold(_read_events(root)).values()
        if record.get("status") == "new" and record.get("route") in ROUTES
        and record.get("route") != "drop"
    )


def _print(record, as_json):
    if as_json:
        print(json.dumps(record, ensure_ascii=False, sort_keys=True))
        return
    if record.get("event") == "ack":
        print("%s %s %s" % (record.get("id"), record.get("status"),
                            record.get("ticket", "")))
        return
    print("%s\t%s\t%s\t%s\t%s\t%s" % (
        record.get("id", ""), record.get("route", ""),
        record.get("item", ""), record.get("thread", ""),
        record.get("kind", ""), record.get("summary", "")))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="osp_trigger")
    parser.add_argument("--root", default=".", help="project root")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest_p = sub.add_parser("ingest", help="normalize and route one trigger")
    ingest_p.add_argument("--source", required=True)
    ingest_p.add_argument("--channel", default="")
    ingest_p.add_argument("--thread", default="")
    ingest_p.add_argument("--item", default="")
    ingest_p.add_argument("--kind", required=True)
    ingest_p.add_argument("--summary", required=True)
    ingest_p.add_argument("--payload", default="")
    ingest_p.add_argument("--external-id", default="")
    ingest_p.add_argument("--id", default="")
    ingest_p.add_argument("--human-required", action="store_true")
    ingest_p.add_argument("--dry-run", action="store_true")
    ingest_p.add_argument("--json", action="store_true")

    list_p = sub.add_parser("list", help="list folded triggers")
    list_p.add_argument("--status", default="new")
    list_p.add_argument("--route", default="")
    list_p.add_argument("--item", default="")
    list_p.add_argument("--thread", default="")
    list_p.add_argument("--limit", type=int, default=20)
    list_p.add_argument("--json", action="store_true")

    ack_p = sub.add_parser("ack", help="mark a trigger handled")
    ack_p.add_argument("--id", required=True)
    ack_p.add_argument("--ticket", default="")
    ack_p.add_argument("--note", default="")
    ack_p.add_argument("--drop", action="store_true")
    ack_p.add_argument("--json", action="store_true")

    thread_p = sub.add_parser("thread", help="show one thread")
    thread_p.add_argument("--thread", required=True)
    thread_p.add_argument("--limit", type=int, default=10)
    thread_p.add_argument("--json", action="store_true")

    count_p = sub.add_parser("count", help="print the pending trigger count")
    count_p.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    root = args.root

    if args.command == "ingest":
        record, error = ingest(
            root, args.source, args.channel, args.thread, args.item, args.kind,
            args.summary, args.payload, args.human_required, args.external_id,
            args.id, args.dry_run,
        )
        if error:
            print(error)
            return 1
        _print(record, args.json)
        return 0

    if args.command == "list":
        for record in list_triggers(root, args.status, args.route, args.item,
                                    args.thread, args.limit):
            _print(record, args.json)
        return 0

    if args.command == "ack":
        record, error = ack(root, args.id, args.ticket, args.note, args.drop)
        if error:
            print(error)
            return 1
        _print(record, args.json)
        return 0

    if args.command == "thread":
        for record in thread_events(root, args.thread, args.limit):
            _print(record, args.json)
        return 0

    if args.command == "count":
        count = pending_count(root)
        print(json.dumps({"pending": count}) if args.json else count)
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
