#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:attention — the machine-local global attention ledger (Phase 4).

The three-slot attention limit is per human, not per project. The ledger at
``~/.osp/attention.jsonl`` stores scheduling metadata only; project content
stays in each project's ``.osp/``. If the home ledger is unwritable, the script
falls back to ``<project>/.osp/attention.jsonl`` with a warning and never
blocks work.

Usage:
  python scripts/osp_attention.py reserve --project proj-a --item K37 \
      --ticket D12 [--slot s1] [--expires-at ISO] [--reason "..."]
  python scripts/osp_attention.py release --slot s1 [--reason "..."]
  python scripts/osp_attention.py release --project proj-a --item K37
  python scripts/osp_attention.py expire [--now ISO]
  python scripts/osp_attention.py status [--json]
  python scripts/osp_attention.py rebuild [--scan <project-root> ...] [--json]
  python scripts/osp_attention.py digest [--scan <project-root> ...] [--max 5]

Exit semantics: a refusal exits 1 with a REFUSED: line; success exits 0.
"""

import argparse
import json
import os
import re
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

DEFAULT_LIMIT = 3
MIN_LIMIT = 2
MAX_LIMIT = 5
DEFAULT_TTL_HOURS = 48
ITEM = re.compile(r"^K\d+$")
TICKET = re.compile(r"^D\d+$")
SLOT = re.compile(r"^s[1-9]\d*$")


def _now():
    return datetime.now().astimezone()


def _iso(value):
    return value.isoformat(timespec="seconds")


def _parse_ts(text):
    value = str(text or "").strip()
    if not value:
        return None
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.astimezone()
    return parsed


def _read_events(path):
    events = []
    path = Path(path)
    if not path.is_file():
        return events
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            event = json.loads(raw)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def _append_event(path, event):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")


@contextmanager
def _locked(path):
    """Serialize ledger reads/writes across threads and processes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as lock:
        lock.seek(0, os.SEEK_END)
        if lock.tell() == 0:
            lock.write(b"\0")
            lock.flush()
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            deadline = time.monotonic() + 5
            while True:
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise
                    time.sleep(0.05)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _home_ledger():
    """The machine-local ledger path; tests monkeypatch this to simulate failure."""
    return Path.home() / ".osp" / "attention.jsonl"


def resolve_ledger(root, explicit=""):
    """Return (ledger_path, fallback). Fall back locally when home is unwritable."""
    if explicit:
        return Path(explicit), False
    try:
        path = _home_ledger()
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8"):
            pass
        return path, False
    except OSError as exc:
        fallback = Path(root) / ".osp" / "attention.jsonl"
        fallback.parent.mkdir(parents=True, exist_ok=True)
        print("WARNING: global attention ledger unwritable (%s); using %s"
              % (exc, fallback), file=sys.stderr)
        return fallback, True


def _lock_path(ledger, explicit=""):
    return Path(explicit) if explicit else Path(ledger).with_name("attention.lock")


def fold_events(events):
    """Fold reserve/release/expire events into the active slot map."""
    active = {}
    for event in events:
        slot = str(event.get("slot_id") or "").strip()
        if not slot:
            continue
        kind = event.get("event")
        if kind == "reserve":
            active[slot] = event
        elif kind in ("release", "expire"):
            active.pop(slot, None)
    return active


def _limit(value):
    try:
        limit = int(value)
    except (TypeError, ValueError):
        raise ValueError("limit must be an integer between %d and %d"
                         % (MIN_LIMIT, MAX_LIMIT))
    if not MIN_LIMIT <= limit <= MAX_LIMIT:
        raise ValueError("limit must be between %d and %d" % (MIN_LIMIT, MAX_LIMIT))
    return limit


def _free_slots(active, limit):
    return ["s%d" % number for number in range(1, limit + 1)
            if "s%d" % number not in active]


def _project_counts(active):
    counts = {}
    for event in active.values():
        project = event.get("project_id") or "?"
        counts[project] = counts.get(project, 0) + 1
    return counts


def _ledger_state(ledger, limit):
    active = fold_events(_read_events(ledger))
    return {
        "limit": limit,
        "used": len(active),
        "free": _free_slots(active, limit),
        "active": sorted(active.values(),
                         key=lambda event: event.get("slot_id", "")),
        "projects": _project_counts(active),
    }


def reserve(root, project, item, ticket, ledger="", lock="", limit=DEFAULT_LIMIT,
            slot="", expires_at="", reason=""):
    """Reserve one slot; return (result, None) or (None, refusal)."""
    project = str(project or "").strip()
    item = str(item or "").strip()
    ticket = str(ticket or "").strip()
    if not project or any(char.isspace() for char in project):
        return None, "REFUSED: reserve needs a project id without whitespace"
    if not ITEM.match(item):
        return None, "REFUSED: item must look like K<n>"
    if not TICKET.match(ticket):
        return None, "REFUSED: ticket must look like D<n>"
    limit = _limit(limit)
    ledger_path, fallback = resolve_ledger(root, ledger)
    if slot and not SLOT.match(slot):
        return None, "REFUSED: slot must look like s<n>"
    expiry = _parse_ts(expires_at) if expires_at else None
    if expires_at and expiry is None:
        return None, "REFUSED: expires-at must be an ISO timestamp"
    now = _now()
    if expiry is None:
        expiry = now + timedelta(hours=DEFAULT_TTL_HOURS)
    if expiry <= now:
        return None, "REFUSED: expiry must be in the future"
    with _locked(_lock_path(ledger_path, lock)):
        active = fold_events(_read_events(ledger_path))
        for event in active.values():
            if (event.get("project_id") == project
                    and event.get("item") == item
                    and event.get("ticket") == ticket):
                return {
                    "status": "already-reserved",
                    "slot_id": event.get("slot_id"),
                    "ledger": str(ledger_path),
                    "fallback": fallback,
                }, None
        if len(active) >= limit:
            return None, ("REFUSED: attention slots full (%d/%d); queue the item"
                          % (len(active), limit))
        if slot:
            if slot in active:
                return None, "REFUSED: slot %s is already reserved" % slot
            chosen = slot
        else:
            free = _free_slots(active, limit)
            if not free:
                return None, ("REFUSED: attention slots full (%d/%d); queue the item"
                              % (len(active), limit))
            chosen = free[0]
        event = {
            "ts": _iso(now),
            "event": "reserve",
            "slot_id": chosen,
            "project_id": project,
            "item": item,
            "ticket": ticket,
            "expires_at": _iso(expiry),
            "reason": str(reason or "").strip(),
        }
        _append_event(ledger_path, event)
    return {
        "status": "reserved",
        "slot_id": chosen,
        "expires_at": event["expires_at"],
        "ledger": str(ledger_path),
        "fallback": fallback,
    }, None


def release(root, slot="", project="", item="", ledger="", lock="", reason=""):
    """Release a slot by id or by project + item; idempotent."""
    slot = str(slot or "").strip()
    project = str(project or "").strip()
    item = str(item or "").strip()
    if not slot and not (project and item):
        return None, "REFUSED: release needs --slot or --project and --item"
    ledger_path, fallback = resolve_ledger(root, ledger)
    with _locked(_lock_path(ledger_path, lock)):
        active = fold_events(_read_events(ledger_path))
        found = None
        if slot:
            found = active.get(slot)
            if found and project and found.get("project_id") != project:
                return None, ("REFUSED: slot %s belongs to %s, not %s"
                              % (slot, found.get("project_id"), project))
            if found and item and found.get("item") != item:
                return None, ("REFUSED: slot %s holds %s, not %s"
                              % (slot, found.get("item"), item))
        else:
            for event in active.values():
                if (event.get("project_id") == project
                        and event.get("item") == item):
                    found = event
                    break
        if found is None:
            return {
                "status": "already-released",
                "slot_id": slot or None,
                "ledger": str(ledger_path),
                "fallback": fallback,
            }, None
        event = {
            "ts": _iso(_now()),
            "event": "release",
            "slot_id": found.get("slot_id"),
            "project_id": found.get("project_id"),
            "item": found.get("item"),
            "ticket": found.get("ticket"),
            "expires_at": found.get("expires_at"),
            "reason": str(reason or "").strip(),
        }
        _append_event(ledger_path, event)
    return {
        "status": "released",
        "slot_id": event["slot_id"],
        "ledger": str(ledger_path),
        "fallback": fallback,
    }, None


def expire(root, now="", ledger="", lock=""):
    """Expire reservations past expires_at; return the freed slots."""
    moment = _parse_ts(now) if now else _now()
    if moment is None:
        return None, "REFUSED: now must be an ISO timestamp"
    ledger_path, fallback = resolve_ledger(root, ledger)
    expired = []
    with _locked(_lock_path(ledger_path, lock)):
        active = fold_events(_read_events(ledger_path))
        for slot, event in sorted(active.items()):
            expiry = _parse_ts(event.get("expires_at"))
            if expiry is None or expiry > moment:
                continue
            _append_event(ledger_path, {
                "ts": _iso(moment),
                "event": "expire",
                "slot_id": slot,
                "project_id": event.get("project_id"),
                "item": event.get("item"),
                "ticket": event.get("ticket"),
                "expires_at": event.get("expires_at"),
                "reason": "expired",
            })
            expired.append(slot)
    return {
        "status": "expired" if expired else "none-expired",
        "slots": expired,
        "ledger": str(ledger_path),
        "fallback": fallback,
    }, None


def status(root=".", ledger="", limit=DEFAULT_LIMIT):
    """Report the active slot set."""
    limit = _limit(limit)
    ledger_path, fallback = resolve_ledger(root, ledger)
    state = _ledger_state(ledger_path, limit)
    state["ledger"] = str(ledger_path)
    state["fallback"] = fallback
    return state, None


def _ticket_number(ticket_id):
    match = re.match(r"^D(\d+)$", str(ticket_id or ""))
    return int(match.group(1)) if match else 0


def _fold_tickets(path):
    folded = {}
    for event in _read_events(path):
        ticket_id = event.get("id")
        if not ticket_id:
            continue
        record = folded.setdefault(ticket_id, {})
        record.update(event)
    return folded


def _scan_units(roots):
    """One unit per (project, item), using the earliest open ticket."""
    grouped = {}
    for root in roots:
        root_path = Path(root).resolve()
        project = root_path.name
        for ticket_id, record in _fold_tickets(
                root_path / ".osp" / "inbox.jsonl").items():
            if record.get("status") != "open":
                continue
            item = str(record.get("item") or "").strip()
            if not item:
                continue
            unit = {
                "project_id": project,
                "item": item,
                "ticket": ticket_id,
                "question": str(record.get("question") or ""),
                "recommendation": str(record.get("recommendation") or ""),
                "human_required": bool(record.get("human_required")),
                "deadline": str(record.get("deadline") or ""),
                "ts": str(record.get("ts") or ""),
            }
            key = (project, item)
            current = grouped.get(key)
            if (current is None
                    or (unit["ts"], _ticket_number(ticket_id))
                    < (current["ts"], _ticket_number(current["ticket"]))):
                grouped[key] = unit
    units = list(grouped.values())
    units.sort(key=lambda unit: (not unit["human_required"],
                                 unit["deadline"] or "9999-12-31",
                                 unit["ts"], unit["project_id"],
                                 unit["item"]))
    return units


def rebuild(root=".", ledger="", scan=None, limit=DEFAULT_LIMIT):
    """Reproduce the active set from events, or from project inboxes with --scan."""
    limit = _limit(limit)
    if scan:
        units = _scan_units(scan)
        active = []
        for index, unit in enumerate(units[:limit], start=1):
            active.append(dict(unit, slot_id="s%d" % index))
        queued = units[limit:]
        return {
            "source": "scan",
            "limit": limit,
            "used": len(active),
            "active": active,
            "queued": queued,
        }, None
    ledger_path, fallback = resolve_ledger(root, ledger)
    state = _ledger_state(ledger_path, limit)
    return {
        "source": "ledger",
        "limit": limit,
        "used": state["used"],
        "active": state["active"],
        "free": state["free"],
        "ledger": str(ledger_path),
        "fallback": fallback,
    }, None


def digest(root=".", ledger="", scan=None, max_items=5):
    """Render at most max_items cross-project tickets with project-prefixed ids."""
    try:
        maximum = max(1, int(max_items))
    except (TypeError, ValueError):
        return None, "REFUSED: max must be a positive integer"
    if scan:
        units = _scan_units(scan)
        rows = []
        for unit in units[:maximum]:
            reference = "%s/%s" % (unit["project_id"], unit["ticket"])
            line = "%s · %s" % (reference, unit["item"])
            if unit.get("question"):
                line += " · " + unit["question"]
            if unit.get("recommendation"):
                line += " (recommend: %s)" % unit["recommendation"]
            rows.append(line)
        return {
            "source": "scan",
            "used": len(units),
            "shown": len(rows),
            "items": rows,
        }, None
    ledger_path, fallback = resolve_ledger(root, ledger)
    active = sorted(fold_events(_read_events(ledger_path)).values(),
                    key=lambda event: event.get("slot_id", ""))
    rows = []
    for event in active[:maximum]:
        rows.append("%s/%s · %s" % (event.get("project_id") or "?", 
                                    event.get("ticket") or "?", 
                                    event.get("item") or "?"))
    return {
        "source": "ledger",
        "used": len(active),
        "shown": len(rows),
        "items": rows,
        "ledger": str(ledger_path),
        "fallback": fallback,
    }, None


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="osp_attention",
        description="Machine-local global attention ledger.")
    parser.add_argument("action", choices=("reserve", "release", "expire",
                                           "status", "rebuild", "digest"))
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    parser.add_argument("--ledger", default="")
    parser.add_argument("--lock", default="")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--project", default="")
    parser.add_argument("--item", default="")
    parser.add_argument("--ticket", default="")
    parser.add_argument("--slot", default="")
    parser.add_argument("--expires-at", default="")
    parser.add_argument("--reason", default="")
    parser.add_argument("--now", default="")
    parser.add_argument("--scan", action="append", default=[])
    parser.add_argument("--max", type=int, default=5, dest="max_items")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        if args.action == "reserve":
            result, error = reserve(
                args.root, args.project, args.item, args.ticket,
                ledger=args.ledger, lock=args.lock, limit=args.limit,
                slot=args.slot, expires_at=args.expires_at, reason=args.reason)
        elif args.action == "release":
            result, error = release(
                args.root, slot=args.slot, project=args.project, item=args.item,
                ledger=args.ledger, lock=args.lock, reason=args.reason)
        elif args.action == "expire":
            result, error = expire(args.root, now=args.now,
                                   ledger=args.ledger, lock=args.lock)
        elif args.action == "status":
            result, error = status(args.root, ledger=args.ledger,
                                   limit=args.limit)
        elif args.action == "rebuild":
            result, error = rebuild(args.root, ledger=args.ledger,
                                    scan=args.scan, limit=args.limit)
        else:
            result, error = digest(args.root, ledger=args.ledger,
                                   scan=args.scan, max_items=args.max_items)
    except (OSError, ValueError) as exc:
        print("REFUSED: %s" % exc, file=sys.stderr)
        return 1
    if error:
        print(error, file=sys.stderr)
        return 1
    if args.json or args.action in ("reserve", "release", "expire"):
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    if args.action == "status":
        print("Attention ledger: %d/%d slots used%s"
              % (result["used"], result["limit"],
                 " (fallback)" if result.get("fallback") else ""))
        for event in result["active"]:
            print("  %s  %s  %s  %s  expires %s"
                  % (event.get("slot_id"), event.get("project_id"),
                     event.get("item"), event.get("ticket"),
                     event.get("expires_at")))
        print("  free: %s" % (", ".join(result["free"]) or "none"))
        return 0
    for line in result.get("items", []):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
