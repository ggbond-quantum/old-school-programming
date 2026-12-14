#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:watchdog — the AM's deterministic health check (Phase 5).

The watchdog is a duty, not a daemon. It checks the gate hooks, docs index,
front-matter, board health, attention queue, a gate-bypass heuristic, and the
worktree; derives a `normal / degraded / frozen` circuit; optionally repairs the
docs index, records failure classes, and writes the `Health` row. Checks that
only apply after opt-in (the OSP Git hooks, the docs index, OSP front-matter)
report `skip` or `warn` instead of failing, so a host project is never judged
against conventions it does not use.

Usage:
  python scripts/osp_watchdog.py check [--root .] [--json] [--write]
      [--repair] [--record-failures] [--strict] [--now ISO]
      [--ledger PATH] [--inbox PATH]

Exit semantics: default exits 0 even with failures; `--strict` exits 1 when a
check fails. A deliberate repair is recorded, never silent.
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    from scripts import osp_attention, osp_board, osp_commit_gate, osp_docs_index
except ImportError:  # direct execution: python scripts/osp_watchdog.py
    import osp_attention
    import osp_board
    import osp_commit_gate
    import osp_docs_index

DOC_DIRS = ("prd", "trd", "specs", "adr", "algorithms", "plans", "sad", "meetings")
HOOKS = ("pre-commit", "commit-msg", "post-commit")
STALE_DAYS = 7
QUEUE_MAX = 6
OLDEST_HOURS = 48
FAILURE_MAP = {
    "gate": ("gate_offline", "am", "restore the Git hooks"),
    "docs_index": ("docs_index_drift", "am", "rebuild the docs index"),
    "front_matter": ("missing_front_matter", "specialist",
                     "backfill the document front-matter"),
    "kanban": ("state_mismatch", "am", "align the board with the documents"),
    "attention": ("queue_overflow", "am", "clear the attention queue"),
    "gate_bypass": ("gate_bypass", "am",
                    "open a risk ticket and audit the commits"),
    "mainline": ("state_mismatch", "am", "clean the worktree"),
}


def _now(value=None):
    if value:
        text = str(value).strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        parsed = datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.astimezone()
        return parsed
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


def _age_hours(text, moment):
    parsed = _parse_ts(text)
    if parsed is None:
        return 0.0
    return max(0.0, (moment - parsed).total_seconds() / 3600.0)


def _read_jsonl(path):
    records = []
    path = Path(path)
    if not path.is_file():
        return records
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            record = json.loads(raw)
        except ValueError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def load_tickets(root, inbox=""):
    """Fold inbox events by ticket id; current state is the last event."""
    path = Path(inbox) if inbox else Path(root) / ".osp" / "inbox.jsonl"
    folded = {}
    for event in _read_jsonl(path):
        ticket_id = event.get("id")
        if not ticket_id:
            continue
        record = folded.setdefault(ticket_id, {})
        record.update(event)
    return folded


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True, timeout=60)


def _check(name, status, detail, **data):
    return {"name": name, "status": status, "detail": detail, "data": data}


def _hooks_dir(root):
    """The project's Git hooks directory, or None outside a repository."""
    hooks = _git(root, "rev-parse", "--git-path", "hooks")
    if hooks.returncode != 0:
        return None
    directory = Path(hooks.stdout.strip())
    if not directory.is_absolute():
        directory = Path(root) / directory
    return directory


def _gate_installed(root, hooks_dir):
    """Whether OSP wired its commit gate here (manifest or a gated hook)."""
    manifest = Path(root) / ".osp" / "install.json"
    try:
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        data = None
    if isinstance(data, dict) and data.get("git_hooks"):
        return True
    for name in HOOKS:
        path = hooks_dir / name
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if osp_commit_gate.hook_calls_gate(text, name):
            return True
    return False


def check_gate(root):
    hooks_dir = _hooks_dir(root)
    if hooks_dir is None:
        return _check("gate", "skip",
                      "not a Git repository; the commit gate is not applicable")
    if not _gate_installed(root, hooks_dir):
        return _check("gate", "skip",
                      "the OSP commit gate is not installed in this project")
    missing = []
    for name in HOOKS:
        path = hooks_dir / name
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        if not path.is_file() or not osp_commit_gate.hook_calls_gate(text, name):
            missing.append(name)
    if missing:
        return _check("gate", "fail",
                      "hook(s) missing or not gated: " + ", ".join(missing))
    errors = Path(root) / ".osp" / "hook-errors.log"
    if errors.is_file() and errors.stat().st_size > 0:
        count = len(errors.read_text(encoding="utf-8", errors="replace").splitlines())
        return _check("gate", "warn", "%d hook error line(s) recorded" % count)
    return _check("gate", "ok", "all three hooks call osp_commit_gate")


def check_docs_index(root):
    path = Path(root) / ".osp" / "docs" / "index.jsonl"
    expected = osp_docs_index.expected_text(root)
    if not path.is_file():
        if expected.strip():
            return _check("docs_index", "warn",
                          "index is missing; rebuild it with --repair")
        return _check("docs_index", "ok", "no documents to index")
    actual = path.read_text(encoding="utf-8")
    if actual != expected:
        return _check("docs_index", "fail", "index is drifted")
    return _check("docs_index", "ok",
                  "index OK (%d entries)" % len(expected.splitlines()))


def check_front_matter(root):
    legacy, invalid = [], []
    scanned = 0
    for dirname in DOC_DIRS:
        directory = Path(root) / "docs" / dirname
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.md")):
            if path.name == "README.md":
                continue
            scanned += 1
            text = path.read_text(encoding="utf-8", errors="replace")
            fields = osp_docs_index.parse_front_matter(text)
            relative = path.relative_to(root).as_posix()
            is_sad = relative.startswith("docs/sad/")
            if fields is None:
                legacy.append(relative)
            elif is_sad:
                # Only a document claiming SAD metadata is held to the SAD
                # contract; other front-matter in docs/sad/ stays legacy.
                claims_sad = any(
                    key in fields for key in ("type", "version", "applies_to"))
                if not claims_sad:
                    legacy.append(relative)
                elif (fields.get("type") != "sad"
                        or not fields.get("version")
                        or not fields.get("applies_to")):
                    invalid.append(relative)
            elif "id" not in fields and "type" not in fields:
                # Unrelated front-matter (title/date/...) is not an OSP claim.
                legacy.append(relative)
            elif not fields.get("id") or not fields.get("type"):
                invalid.append(relative)
    if invalid:
        return _check("front_matter", "fail",
                      "%d document(s) with incomplete front-matter: %s"
                      % (len(invalid), ", ".join(invalid[:3])))
    if legacy:
        return _check("front_matter", "warn",
                      "%d legacy document(s) without OSP front-matter (allowed)"
                      % len(legacy))
    if not scanned:
        return _check("front_matter", "ok", "no OSP documents to check")
    return _check("front_matter", "ok", "every document has OSP front-matter")


def check_kanban(root, moment):
    rows = osp_board.load(root)
    if not rows:
        return _check("kanban", "ok", "board is empty")
    done = {row.get("id") for row in rows if row.get("status") == "done"}
    bad_parents = []
    for row in rows:
        if row.get("status") != "done":
            continue
        children = [child for child in rows
                    if child.get("parent") == row.get("id")
                    and child.get("status") != "done"]
        if children:
            bad_parents.append(row.get("id"))
    if bad_parents:
        return _check("kanban", "fail",
                      "done parent(s) with unfinished children: %s"
                      % ", ".join(bad_parents))
    stale = []
    for row in rows:
        if row.get("status") != "doing":
            continue
        updated = _parse_ts(row.get("updated"))
        if updated is None:
            continue
        if (moment - updated).days > STALE_DAYS:
            stale.append(row.get("id"))
    if stale:
        return _check("kanban", "warn",
                      "doing row(s) stale for more than %d days: %s"
                      % (STALE_DAYS, ", ".join(stale)))
    return _check("kanban", "ok",
                  "%d row(s); no stale doing or unfinished children" % len(rows))


def check_attention(root, moment, ledger="", inbox=""):
    tickets = load_tickets(root, inbox)
    open_tickets = [record for record in tickets.values()
                    if record.get("status") == "open"]
    oldest = max((_age_hours(record.get("ts"), moment)
                  for record in open_tickets), default=0.0)
    try:
        state, error = osp_attention.status(root, ledger=ledger)
    except (OSError, ValueError) as exc:
        return _check("attention", "warn",
                      "attention ledger unavailable: %s" % exc,
                      queue=len(open_tickets), oldest_hours=round(oldest, 1))
    if error:
        return _check("attention", "warn", error)
    fallback = bool(state.get("fallback"))
    if len(open_tickets) > QUEUE_MAX:
        return _check("attention", "warn",
                      "queue depth %d exceeds %d" % (len(open_tickets), QUEUE_MAX),
                      queue=len(open_tickets), oldest_hours=round(oldest, 1),
                      fallback=fallback)
    if oldest > OLDEST_HOURS:
        return _check("attention", "warn",
                      "oldest ticket is %.1fh (> %dh)"
                      % (oldest, OLDEST_HOURS),
                      queue=len(open_tickets), oldest_hours=round(oldest, 1),
                      fallback=fallback)
    if fallback:
        return _check("attention", "warn",
                      "attention ledger is using the project-local fallback",
                      queue=len(open_tickets), oldest_hours=round(oldest, 1),
                      fallback=True)
    return _check("attention", "ok",
                  "%d open ticket(s); %d/%d slots used"
                  % (len(open_tickets), state.get("used", 0),
                     state.get("limit", 3)),
                  queue=len(open_tickets), oldest_hours=round(oldest, 1),
                  fallback=False)


def check_gate_bypass(root, moment, days=STALE_DAYS):
    hooks_dir = _hooks_dir(root)
    if hooks_dir is None or not _gate_installed(root, hooks_dir):
        return _check("gate_bypass", "skip",
                      "the commit gate is not installed; bypass check not applicable")
    since = _iso(moment - timedelta(days=days))
    log = _git(root, "log", "--since=" + since, "--pretty=format:%H")
    commits = [line for line in log.stdout.splitlines() if line.strip()] \
        if log.returncode == 0 else []
    cutoff = moment.timestamp() - days * 86400
    history = Path(root) / ".osp" / "commit-history"
    archives = []
    if history.is_dir():
        for path in history.glob("*.json"):
            try:
                if path.stat().st_mtime >= cutoff:
                    archives.append(path)
            except OSError:
                continue
    if len(commits) > len(archives):
        return _check("gate_bypass", "warn",
                      "%d commit(s) vs %d archived request(s) in %d days "
                      "(heuristic, not proof)"
                      % (len(commits), len(archives), days),
                      commits=len(commits), archives=len(archives))
    return _check("gate_bypass", "ok",
                  "%d commit(s) and %d archived request(s)"
                  % (len(commits), len(archives)),
                  commits=len(commits), archives=len(archives))


def check_mainline(root):
    if _hooks_dir(root) is None:
        return _check("mainline", "skip",
                      "not a Git repository; worktree check not applicable")
    status = _git(root, "status", "--porcelain", "--untracked-files=no")
    if status.returncode != 0:
        return _check("mainline", "fail", "cannot read the worktree status")
    changes = [line for line in status.stdout.splitlines() if line.strip()]
    branch = _git(root, "symbolic-ref", "--short", "-q", "HEAD")
    if branch.returncode != 0:
        return _check("mainline", "warn", "detached HEAD")
    name = branch.stdout.strip()
    if changes:
        return _check("mainline", "warn",
                      "%d tracked change(s) on %s" % (len(changes), name),
                      branch=name, changes=len(changes))
    return _check("mainline", "ok", "clean worktree on %s" % name,
                  branch=name, changes=0)


def _confirmed_bypasses(root, moment, days=STALE_DAYS):
    """Count human-confirmed gate-bypass failures in the window."""
    count = 0
    for event in _read_jsonl(Path(root) / ".osp" / "failures.jsonl"):
        if event.get("class") != "gate_bypass":
            continue
        ts = _parse_ts(event.get("ts"))
        if ts is not None and (moment - ts).days <= days:
            count += 1
    return count


def _circuit(checks, tickets, moment, confirmed_bypasses=0):
    by_name = {check["name"]: check for check in checks}
    if by_name["gate"]["status"] == "fail":
        return "frozen"
    if confirmed_bypasses >= 2:
        return "frozen"
    one_way_stale = any(
        record.get("status") == "open"
        and record.get("reversibility") == "one-way"
        and _age_hours(record.get("ts"), moment) > OLDEST_HOURS
        for record in tickets.values())
    if one_way_stale:
        return "frozen"
    if by_name["docs_index"]["status"] == "fail":
        return "degraded"
    if by_name["attention"]["status"] == "warn":
        return "degraded"
    if by_name["kanban"]["status"] == "fail":
        return "degraded"
    return "normal"


def write_health(root, report):
    """Replace only the Health row; preserve every other state row."""
    path = Path(root) / ".osp" / "state.md"
    health = ("watchdog: %s; %d ok / %d warn / %d fail (%s)"
              % (report["circuit"], report["summary"]["ok"],
                 report["summary"]["warn"], report["summary"]["fail"],
                 report["ts"]))
    lines = []
    if path.is_file():
        lines = path.read_text(encoding="utf-8").splitlines()
    replaced = False
    for index, line in enumerate(lines):
        if line.startswith("| Health"):
            lines[index] = "| Health | %s |" % health
            replaced = True
    if not replaced:
        if not lines:
            lines = [
                "# OSP state (machine-maintained; do not edit by hand; view via /osp-status)",
                "",
                "| Current task | (not set) |",
                "| Last action | - |",
                "| Next step | (pending) |",
                "| Steps | 0 |",
                "| Enforcement | OBSERVING |",
            ]
        lines.append("| Health | %s |" % health)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return health


def record_failures(root, report):
    """Append one failure class per failed check; dedupe per day."""
    path = Path(root) / ".osp" / "failures.jsonl"
    existing = _read_jsonl(path)
    seen = {(record.get("class"), record.get("item"), record.get("detail"),
             str(record.get("ts", ""))[:10]) for record in existing}
    appended = []
    for check in report["checks"]:
        if check["status"] != "fail" and not (
                check["name"] == "attention"
                and check["status"] == "warn"):
            continue
        if check["name"] == "attention":
            data = check.get("data", {})
            if data.get("fallback") and not (
                    data.get("queue", 0) > QUEUE_MAX
                    or data.get("oldest_hours", 0) > OLDEST_HOURS):
                class_name, owner, response = (
                    "ledger_unwritable", "am",
                    "restore the home ledger or continue on the fallback")
            else:
                class_name, owner, response = FAILURE_MAP["attention"]
        else:
            class_name, owner, response = FAILURE_MAP[check["name"]]
        key = (class_name, "", check["detail"], report["ts"][:10])
        if key in seen:
            continue
        event = {
            "ts": report["ts"],
            "class": class_name,
            "item": "",
            "detail": check["detail"],
            "owner": owner,
            "response": response,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True)
                         + "\n")
        seen.add(key)
        appended.append(event)
    return appended


def check(root, now=None, ledger="", inbox="", repair=False, record=False,
          write=False):
    root = Path(root).resolve()
    moment = _now(now)
    checks = [
        check_gate(root),
        check_docs_index(root),
        check_front_matter(root),
        check_kanban(root, moment),
        check_attention(root, moment, ledger=ledger, inbox=inbox),
        check_gate_bypass(root, moment),
        check_mainline(root),
    ]
    repairs = []
    docs_index = next(item for item in checks
                      if item["name"] == "docs_index")
    if repair and docs_index["status"] in ("fail", "warn"):
        osp_docs_index.rebuild(root)
        repairs.append("docs index rebuilt")
        checks = [
            check_gate(root),
            check_docs_index(root),
            check_front_matter(root),
            check_kanban(root, moment),
            check_attention(root, moment, ledger=ledger, inbox=inbox),
            check_gate_bypass(root, moment),
            check_mainline(root),
        ]
    summary = {
        "ok": sum(1 for item in checks if item["status"] == "ok"),
        "warn": sum(1 for item in checks if item["status"] == "warn"),
        "fail": sum(1 for item in checks if item["status"] == "fail"),
    }
    report = {
        "ts": _iso(moment),
        "circuit": _circuit(checks, load_tickets(root, inbox), moment,
                            confirmed_bypasses=_confirmed_bypasses(root, moment)),
        "checks": checks,
        "summary": summary,
        "repairs": repairs,
    }
    if record:
        report["recorded"] = record_failures(root, report)
    if write:
        report["health"] = write_health(root, report)
    return report


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="osp_watchdog",
        description="Run the AM's watchdog checks.")
    parser.add_argument("action", choices=("check",), default="check",
                        nargs="?")
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--record-failures", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--now", default="")
    parser.add_argument("--ledger", default="")
    parser.add_argument("--inbox", default="")
    args = parser.parse_args(argv)
    try:
        report = check(args.root, now=args.now, ledger=args.ledger,
                       inbox=args.inbox, repair=args.repair,
                       record=args.record_failures, write=args.write)
    except (OSError, ValueError) as exc:
        print("REFUSED: %s" % exc, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    else:
        print("watchdog: %s; %d ok / %d warn / %d fail"
              % (report["circuit"], report["summary"]["ok"],
                 report["summary"]["warn"], report["summary"]["fail"]))
        for item in report["checks"]:
            print("  %-12s %-4s %s" % (item["name"], item["status"],
                                       item["detail"]))
        if report["repairs"]:
            print("  repairs: " + "; ".join(report["repairs"]))
    if args.strict and report["summary"]["fail"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
