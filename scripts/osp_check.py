#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:check — read-only integrity check for the `.osp/` state directory.

Exit codes:
- 0 healthy (warnings are allowed)
- 1 incomplete (required files are missing; `osp_init.py` can fill them)
- 2 corrupt or unsafe (a human must act; init must not write)

The check never writes, repairs, deletes, or follows a symlinked `.osp`.
Delivery drift (worklog commits vs git, commit-history archives vs worklog,
kanban done notes, worker-done evidence) is reported as warnings only.
Standard library only.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REQUIRED = (
    "contract.json",
    "state.md",
    "ledger.jsonl",
    "kanban.md",
    "capabilities.md",
    "context/architecture.md",
    "context/receipt.json",
)
OPTIONAL_INSTALL = ("config.json", "install.json")
STATE_LABELS = (
    "Current task",
    "Last action",
    "Next step",
    "Steps",
    "Enforcement",
    "Health",
)
RECEIPT_KEYS = ("generator", "timestamp", "files_scanned", "dirs",
                "dependency_analysis")
DRIFT_SKIP = {".git", ".osp", "node_modules", "__pycache__", ".venv", "venv",
              "dist", "build", ".idea", ".vscode", "target", ".pytest_cache"}
DRIFT_AGE_DAYS = 7


def _base(root):
    return {
        "status": "healthy",
        "exit_code": 0,
        "root": root,
        "unsafe": False,
        "missing": [],
        "corrupt": [],
        "warnings": [],
        "checked": [],
        "git": {"repository": False, "commits": 0},
        "drift": {},
    }


def _finalize(result):
    if result["corrupt"] or result["unsafe"]:
        result["status"] = "corrupt"
        result["exit_code"] = 2
    elif result["missing"]:
        result["status"] = "incomplete"
        result["exit_code"] = 1
    else:
        result["status"] = "healthy"
        result["exit_code"] = 0
    result["missing"] = sorted(set(result["missing"]))
    result["corrupt"] = sorted(set(result["corrupt"]))
    result["warnings"] = sorted(set(result["warnings"]))
    result["checked"] = sorted(set(result["checked"]))
    return result


def _read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _load_json(path):
    return json.loads(_read_text(path))


def _git_info(root):
    """(is_repository, commit_count); never raises."""
    is_repo = False
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=root, capture_output=True, timeout=5,
        )
        is_repo = (proc.returncode == 0
                   and proc.stdout.decode("utf-8", "replace").strip() == "true")
    except Exception:
        is_repo = False
    commits = 0
    if is_repo:
        try:
            proc = subprocess.run(
                ["git", "rev-list", "--count", "HEAD"],
                cwd=root, capture_output=True, timeout=5,
            )
            if proc.returncode == 0:
                commits = int(proc.stdout.decode("utf-8", "replace").strip() or 0)
        except Exception:
            commits = 0
    return is_repo, commits


def _check_contract(path, result):
    try:
        data = _load_json(path)
    except Exception as exc:
        result["corrupt"].append(f"contract.json: {exc}")
        return
    if not isinstance(data, dict):
        result["corrupt"].append("contract.json: not a JSON object")
    elif data.get("mode") not in ("OBSERVING", "ARMED"):
        result["corrupt"].append(
            "contract.json: mode must be OBSERVING or ARMED")


def _check_state(path, result):
    try:
        text = _read_text(path)
    except Exception as exc:
        result["corrupt"].append(f"state.md: {exc}")
        return
    missing = [label for label in STATE_LABELS
               if not re.search(r"^\|\s*%s\s*\|" % re.escape(label), text,
                                re.MULTILINE)]
    if missing:
        result["corrupt"].append(
            "state.md: missing rows " + ", ".join(missing))
        return
    match = re.search(r"^\|\s*Steps\s*\|\s*([^|]*)\|", text, re.MULTILINE)
    try:
        int(match.group(1).strip())
    except Exception:
        result["corrupt"].append("state.md: Steps is not an integer")


def _check_ledger(path, result):
    try:
        text = _read_text(path)
    except Exception as exc:
        result["corrupt"].append(f"ledger.jsonl: {exc}")
        return
    lines = [line for line in text.splitlines() if line.strip()]
    last = len(lines) - 1
    for index, line in enumerate(lines):
        try:
            json.loads(line)
        except Exception:
            if index == last:
                result["warnings"].append(
                    "ledger.jsonl: trailing partial line (warning)")
            else:
                result["corrupt"].append(
                    f"ledger.jsonl: invalid JSON on line {index + 1}")
                return


def _check_kanban(path, result):
    try:
        text = _read_text(path)
    except Exception as exc:
        result["corrupt"].append(f"kanban.md: {exc}")
        return
    try:
        from scripts import osp_board
    except ImportError:
        import osp_board
    header = "| " + " | ".join(osp_board.COLUMNS) + " |"
    if header not in text:
        result["corrupt"].append("kanban.md: board header is missing")
    if "|---|" not in text:
        result["corrupt"].append("kanban.md: header separator is missing")


def _check_capabilities(path, result):
    try:
        text = _read_text(path)
    except UnicodeDecodeError:
        result["warnings"].append("capabilities.md: not valid UTF-8 (warning)")
        return
    except Exception as exc:
        result["corrupt"].append(f"capabilities.md: {exc}")
        return
    if "## Agents" not in text or "| Agent |" not in text:
        result["corrupt"].append(
            "capabilities.md: per-agent inventory table is missing")


def _check_architecture(path, result):
    try:
        text = _read_text(path)
    except UnicodeDecodeError:
        result["warnings"].append(
            "context/architecture.md: not valid UTF-8 (warning)")
        return
    except Exception as exc:
        result["corrupt"].append(f"context/architecture.md: {exc}")
        return
    if "```mermaid" not in text:
        result["corrupt"].append(
            "context/architecture.md: mermaid block is missing")


def _check_receipt(path, result):
    try:
        data = _load_json(path)
    except Exception as exc:
        result["corrupt"].append(f"context/receipt.json: {exc}")
        return
    if not isinstance(data, dict):
        result["corrupt"].append("context/receipt.json: not a JSON object")
        return
    missing = [key for key in RECEIPT_KEYS if key not in data]
    if missing:
        result["corrupt"].append(
            "context/receipt.json: missing keys " + ", ".join(missing))
    for key in ("files_scanned", "dirs"):
        if key in data and not isinstance(data[key], int):
            result["corrupt"].append(
                f"context/receipt.json: {key} is not an integer")
    result["drift"]["receipt_timestamp"] = data.get("timestamp")
    result["drift"]["receipt_dirs"] = data.get("dirs")
    result["drift"]["receipt_commits"] = data.get("git_commits_total")


def _check_optional_install(root, result):
    for name in OPTIONAL_INSTALL:
        path = os.path.join(root, ".osp", name)
        if not os.path.exists(path):
            continue
        result["checked"].append(name)
        try:
            data = _load_json(path)
        except Exception as exc:
            result["corrupt"].append(f"{name}: {exc}")
            continue
        if not isinstance(data, dict):
            result["corrupt"].append(f"{name}: not a JSON object")
            continue
        osp_root = data.get("osp_root")
        if osp_root and not os.path.isdir(osp_root):
            result["warnings"].append(
                f"{name}: osp_root does not exist ({osp_root})")


def _check_git_summary(root, result, is_repo, commits):
    path = os.path.join(root, ".osp", "context", "git-summary.md")
    if not os.path.exists(path):
        if commits > 0:
            result["missing"].append("context/git-summary.md")
        elif is_repo:
            result["warnings"].append(
                "context/git-summary.md: not required (git has no commits)")
        return
    result["checked"].append("context/git-summary.md")
    try:
        _read_text(path)
    except Exception:
        result["warnings"].append(
            "context/git-summary.md: not valid UTF-8 (warning)")


def _top_dirs(root):
    try:
        return sum(1 for entry in os.scandir(root)
                   if entry.is_dir() and entry.name not in DRIFT_SKIP)
    except Exception:
        return 0


def _drift(root, result, is_repo, commits):
    drift = result["drift"]
    timestamp = drift.pop("receipt_timestamp", None)
    receipt_dirs = drift.pop("receipt_dirs", None)
    receipt_commits = drift.pop("receipt_commits", None)

    if timestamp:
        try:
            age = (datetime.now() - datetime.fromisoformat(timestamp)).days
            drift["receipt_age_days"] = age
            if age > DRIFT_AGE_DAYS:
                result["warnings"].append(
                    f"drift: receipt is {age} days old")
        except Exception:
            result["warnings"].append(
                "drift: receipt timestamp is not ISO-8601")

    if isinstance(receipt_commits, int) and is_repo:
        drift["commits_since_receipt"] = commits - receipt_commits
        if commits != receipt_commits:
            result["warnings"].append(
                f"drift: {commits - receipt_commits} commit(s) since receipt")

    if isinstance(receipt_dirs, int):
        current = _top_dirs(root)
        drift["dirs_now"] = current
        if current != receipt_dirs:
            result["warnings"].append(
                f"drift: directory count changed ({receipt_dirs} -> {current})")


def _git_resolves(root, ref):
    """True when ref names a commit object in the repository."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--verify", "--quiet",
             str(ref) + "^{commit}"],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 0


def _check_delivery(root, result, is_repo):
    """Read-only delivery drift: worklog vs git vs archives vs kanban notes.

    Warnings only — legacy noise is tolerated and the exit code stays 0.
    Counts land under result["drift"]["delivery"].
    """
    try:
        from scripts import osp_board, osp_worklog
    except ImportError:
        import osp_board
        import osp_worklog

    counts = {"bad_commits": 0, "unmatched_archives": 0,
              "orphan_done_notes": 0, "missing_evidence": 0}
    records = []
    for path in sorted((Path(root) / ".osp" / "roles").glob("*/worklog.jsonl")):
        records.extend(osp_worklog.iter_records(path))

    resolved = {}

    def resolves(ref):
        if ref not in resolved:
            resolved[ref] = is_repo and _git_resolves(root, ref)
        return resolved[ref]

    for record in records:
        item = record.get("item") or "?"
        commit = str(record.get("commit") or "").strip()
        if commit and is_repo and not resolves(commit):
            counts["bad_commits"] += 1
            result["warnings"].append(
                f"delivery: worklog commit {commit} ({item}) does not "
                "resolve in git")
        event = record.get("event") or ""
        summary = str(record.get("summary") or "")
        is_done = (event == "worker-done"
                   or (not event and summary.startswith("worker-done")))
        if is_done and not str(record.get("evidence") or "").strip():
            counts["missing_evidence"] += 1
            result["warnings"].append(
                f"delivery: worker-done record for {item} has empty evidence")

    history = Path(root) / ".osp" / "commit-history"
    for path in sorted(history.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        item = str(data.get("item") or "").strip()
        if not item:
            continue
        expected = "worker-done: " + str(data.get("message") or "").strip()
        if not any(record.get("item") == item
                   and str(record.get("summary") or "") == expected
                   for record in records):
            counts["unmatched_archives"] += 1
            result["warnings"].append(
                f"delivery: archive {path.name} has no worklog record "
                f"for {item}")

    for row in osp_board.load(root):
        match = re.search(r"(?:^|\s)done=(\S+)", row.get("note") or "")
        if not match:
            continue
        digest = match.group(1)
        item = row.get("id")
        if (is_repo and not resolves(digest)) or not any(
                record.get("item") == item for record in records):
            counts["orphan_done_notes"] += 1
            result["warnings"].append(
                f"delivery: {item} done={digest} lacks a resolving commit "
                "or a worklog record")

    result["drift"]["delivery"] = counts


def check(root):
    """Return the integrity result for `root`; never raises for file issues."""
    root = os.path.abspath(root)
    result = _base(root)
    osp = os.path.join(root, ".osp")

    if os.path.islink(osp):
        result["unsafe"] = True
        result["corrupt"].append(".osp: symlink refused")
        return _finalize(result)
    if os.path.exists(osp) and not os.path.isdir(osp):
        result["unsafe"] = True
        result["corrupt"].append(".osp: not a directory")
        return _finalize(result)
    if not os.path.isdir(osp):
        result["missing"].append(".osp")
        return _finalize(result)

    is_repo, commits = _git_info(root)
    result["git"] = {"repository": is_repo, "commits": commits}

    checkers = {
        "contract.json": _check_contract,
        "state.md": _check_state,
        "ledger.jsonl": _check_ledger,
        "kanban.md": _check_kanban,
        "capabilities.md": _check_capabilities,
        "context/architecture.md": _check_architecture,
        "context/receipt.json": _check_receipt,
    }
    for rel in REQUIRED:
        path = os.path.join(osp, *rel.split("/"))
        if not os.path.isfile(path):
            result["missing"].append(rel)
            continue
        result["checked"].append(rel)
        try:
            checkers[rel](path, result)
        except Exception as exc:
            result["corrupt"].append(f"{rel}: {exc}")

    _check_optional_install(root, result)
    _check_git_summary(root, result, is_repo, commits)
    _drift(root, result, is_repo, commits)
    try:
        _check_delivery(root, result, is_repo)
    except Exception as exc:
        result["warnings"].append(f"delivery drift check failed: {exc}")
    return _finalize(result)


def _render(result):
    lines = [
        f"osp-check: {result['status']} (exit {result['exit_code']})",
        f"root: {result['root']}",
        "git: %s, %d commit(s)" % (
            "repository" if result["git"]["repository"] else "none",
            result["git"]["commits"],
        ),
    ]
    for key in ("missing", "corrupt", "warnings"):
        if result[key]:
            lines.append(f"{key}: " + "; ".join(result[key]))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_check", description="Read-only .osp/ integrity check")
    parser.add_argument("--root", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(
        args.root
        or os.environ.get("TRAE_PROJECT_DIR")
        or os.environ.get("CLAUDE_PROJECT_DIR")
        or os.getcwd()
    )
    try:
        result = check(root)
    except Exception as exc:
        result = _base(root)
        result["status"] = "corrupt"
        result["exit_code"] = 2
        result["corrupt"] = [f"internal error: {exc}"]
        result = _finalize(result)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(_render(result))
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
