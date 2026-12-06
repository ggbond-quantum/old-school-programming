#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:metrics — the weekly attention/flow/quality review (Phase 5).

Reads the board, inbox, worklogs, docs index, commit archives, and failure log;
prints a factual weekly review. It is read-only except `record-failure`, which
appends one failure-class event for the watchdog or the AM.

Usage:
  python scripts/osp_metrics.py weekly [--root .] [--days 7] [--json]
      [--now ISO] [--ledger PATH] [--inbox PATH]
  python scripts/osp_metrics.py record-failure --class <class> [--item K<n>]
      [--detail "..."] [--owner <role>] [--response "..."] [--root .]

Exit semantics: a refusal exits 1 with a REFUSED: line; success exits 0.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    from scripts import osp_attention, osp_board, osp_watchdog, osp_worklog
except ImportError:  # direct execution: python scripts/osp_metrics.py
    import osp_attention
    import osp_board
    import osp_watchdog
    import osp_worklog

FAILURE_CLASSES = {
    "attention_silence", "ambiguous_answer", "slot_overflow", "queue_overflow",
    "worker_stall", "worker_lost", "scope_violation", "gate_bypass",
    "role_overreach", "docs_index_drift", "state_mismatch",
    "missing_front_matter", "orphan_item", "circular_dependency",
    "orca_unavailable", "am_crash", "gate_offline", "ledger_unwritable",
    "hook_failure",
}


def _counts(values):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return counts


def _tickets(root, inbox):
    return [
        record for record in osp_watchdog.load_tickets(root, inbox).values()
        if record.get("status") == "open"
    ]


def _worklogs(root, cutoff_date):
    entries, roles = 0, set()
    roles_dir = Path(root) / ".osp" / "roles"
    if not roles_dir.is_dir():
        return entries, roles
    for path in sorted(roles_dir.glob("*/worklog.jsonl")):
        roles.add(path.parent.name)
        for record in osp_worklog.iter_records(path):
            # Records may carry a date-only or a minute-stamp date; both
            # count for the day via the normalized YYYY-MM-DD prefix.
            if osp_worklog.record_day(record) >= cutoff_date:
                entries += 1
    return entries, roles


def _failures(root, cutoff_iso):
    events = osp_watchdog._read_jsonl(Path(root) / ".osp" / "failures.jsonl")
    recent = [event for event in events
              if str(event.get("ts") or "") >= cutoff_iso]
    return _counts(str(event.get("class") or "unknown") for event in recent)


def weekly(root, days=7, now=None, ledger="", inbox=""):
    """Build the weekly review dict and markdown."""
    try:
        window = int(days)
    except (TypeError, ValueError):
        return None, "REFUSED: days must be a positive integer"
    if window < 1:
        return None, "REFUSED: days must be a positive integer"
    moment = osp_watchdog._now(now)
    cutoff = moment - timedelta(days=window)
    cutoff_iso = osp_watchdog._iso(cutoff)
    cutoff_date = cutoff.date().isoformat()
    root = Path(root).resolve()

    tickets = _tickets(root, inbox)
    oldest = max((osp_watchdog._age_hours(record.get("ts"), moment)
                  for record in tickets), default=0.0)
    try:
        slots, _ = osp_attention.status(root, ledger=ledger)
    except (OSError, ValueError) as exc:
        slots = {"used": None, "limit": 3, "projects": {},
                 "error": str(exc)}

    rows = osp_board.load(root)
    done_in_window = []
    stale_doing = []
    for row in rows:
        updated = osp_watchdog._parse_ts(row.get("updated"))
        if updated is None:
            continue
        if row.get("status") == "done" and updated >= cutoff:
            done_in_window.append(row.get("id"))
        if row.get("status") == "doing" and updated < cutoff:
            stale_doing.append(row.get("id"))
    worklog_entries, roles = _worklogs(root, cutoff_date)
    docs = osp_watchdog.check_docs_index(root)
    bypass = osp_watchdog.check_gate_bypass(root, moment)
    failures = _failures(root, cutoff_iso)

    report = {
        "window_days": window,
        "as_of": osp_watchdog._iso(moment),
        "attention": {
            "open_tickets": len(tickets),
            "oldest_hours": round(oldest, 1),
            "human_required": sum(1 for record in tickets
                                  if record.get("human_required")),
            "by_type": _counts(str(record.get("type") or "unknown")
                               for record in tickets),
            "queue_depth": len(tickets),
            "slots": {
                "used": slots.get("used"),
                "limit": slots.get("limit"),
                "projects": slots.get("projects", {}),
                "fallback": slots.get("fallback", False),
            },
        },
        "flow": {
            "items": len(rows),
            "by_status": _counts(str(row.get("status") or "unknown")
                                 for row in rows),
            "by_type": _counts(str(row.get("type") or "unknown")
                               for row in rows),
            "done_in_window": len(done_in_window),
            "stale_doing": len(stale_doing),
            "worklog_entries": worklog_entries,
            "roles": sorted(roles),
        },
        "quality": {
            "docs_index": docs["status"],
            "docs_detail": docs["detail"],
            "commits": bypass.get("data", {}).get("commits", 0),
            "archived_requests": bypass.get("data", {}).get("archives", 0),
            "gate_bypass_suspects": max(
                0, bypass.get("data", {}).get("commits", 0)
                - bypass.get("data", {}).get("archives", 0)),
            "failure_classes": failures,
        },
    }
    attention = report["attention"]
    flow = report["flow"]
    quality = report["quality"]
    lines = [
        "# Weekly review — %s (last %d days)" % (moment.date(), window),
        "",
        "## Attention",
        "",
        "- Open tickets: %d (%d mandatory)"
        % (attention["open_tickets"], attention["human_required"]),
        "- Oldest ticket: %.1f hours" % attention["oldest_hours"],
        "- Queue depth: %d" % attention["queue_depth"],
        "- By type: %s"
        % (", ".join("%s %d" % item for item in sorted(attention["by_type"].items()))
           or "none"),
        "- Slots: %s/%s used; projects: %s"
        % (attention["slots"]["used"], attention["slots"]["limit"],
           ", ".join("%s %d" % item
                     for item in sorted(attention["slots"]["projects"].items()))
           or "none"),
        "",
        "## Flow",
        "",
        "- Work items: %d; done in window: %d; stale doing: %d"
        % (flow["items"], flow["done_in_window"], flow["stale_doing"]),
        "- By status: %s"
        % (", ".join("%s %d" % item for item in sorted(flow["by_status"].items()))
           or "none"),
        "- By type: %s"
        % (", ".join("%s %d" % item for item in sorted(flow["by_type"].items()))
           or "none"),
        "- Worklog entries: %d across %d role(s)"
        % (flow["worklog_entries"], len(flow["roles"])),
        "",
        "## Quality",
        "",
        "- Docs index: %s (%s)" % (quality["docs_index"], quality["docs_detail"]),
        "- Commits vs archived requests: %d / %d"
        % (quality["commits"], quality["archived_requests"]),
        "- Gate-bypass suspects: %d" % quality["gate_bypass_suspects"],
        "- Failure classes: %s"
        % (", ".join("%s %d" % item
                     for item in sorted(quality["failure_classes"].items()))
           or "none"),
        "",
        "## Retro prompts",
        "",
        "- Did any item exceed its touch budget?",
        "- Was there rework (a rejected or reopened acceptance)?",
        "- Was a recommendation overridden?",
        "",
    ]
    report["markdown"] = "\n".join(lines)
    return report, None


def record_failure(root, class_name, item="", detail="", owner="am",
                   response="", now=None):
    """Append one failure-class event; return (event, None) or (None, refusal)."""
    class_name = str(class_name or "").strip()
    if class_name not in FAILURE_CLASSES:
        return None, ("REFUSED: unknown failure class %r (use one of: %s)"
                      % (class_name, ", ".join(sorted(FAILURE_CLASSES))))
    if item and not item.startswith("K"):
        return None, "REFUSED: item must look like K<n>"
    event = {
        "ts": osp_watchdog._iso(osp_watchdog._now(now)),
        "class": class_name,
        "item": str(item or "").strip(),
        "detail": str(detail or "").strip(),
        "owner": str(owner or "am").strip(),
        "response": str(response or "").strip(),
    }
    path = Path(root) / ".osp" / "failures.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
    return event, None


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="osp_metrics",
        description="Weekly attention/flow/quality review and failure recording.")
    parser.add_argument("action", choices=("weekly", "record-failure"))
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--now", default="")
    parser.add_argument("--ledger", default="")
    parser.add_argument("--inbox", default="")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--class", dest="class_name", default="")
    parser.add_argument("--item", default="")
    parser.add_argument("--detail", default="")
    parser.add_argument("--owner", default="am")
    parser.add_argument("--response", default="")
    args = parser.parse_args(argv)

    if args.action == "weekly":
        report, error = weekly(args.root, days=args.days, now=args.now,
                               ledger=args.ledger, inbox=args.inbox)
        if error:
            print(error, file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(report, ensure_ascii=False, sort_keys=True))
        else:
            print(report["markdown"], end="")
        return 0
    event, error = record_failure(
        args.root, args.class_name, item=args.item, detail=args.detail,
        owner=args.owner, response=args.response, now=args.now)
    if error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(event, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
