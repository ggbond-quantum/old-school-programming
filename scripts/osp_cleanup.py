#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:cleanup — remove generated legacy paths, never project truth (Phase 5).

`plan` is the default and deletes nothing. `apply` removes only the generated
paths listed below; protected paths are refused.

Usage:
  python scripts/osp_cleanup.py [plan|apply] [--root .] [--json]

Exit semantics: a refusal exits 1 with a REFUSED: line; success exits 0.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

GENERATED = (
    ".osp/context/graphs",
    ".osp/context/metrics",
    "build",
    "plugin",
    ".osp/role-server.log",
    ".osp/role-server.pid",
    ".osp/roles.db",
    ".osp/roles.db-wal",
    ".osp/roles.db-shm",
    ".screenshots",
)
PROTECTED = (
    "docs",
    "roles",
    ".osp/roles",
    ".osp/kanban.md",
    ".osp/inbox.jsonl",
    ".osp/state.md",
    ".osp/plan.md",
    ".osp/context/architecture.md",
    ".osp/context/git-summary.md",
    ".osp/context/receipt.json",
    "scripts",
    "tests",
    "skills",
    "templates",
    "rules",
    ".git",
    ".trae",
)


def _full(root, relative):
    path = Path(relative)
    return path if path.is_absolute() else Path(root) / path


def _within(root, path):
    root = Path(os.path.abspath(root))
    target = Path(os.path.abspath(path))
    try:
        target.relative_to(root)
        return True
    except ValueError:
        return False


def _exists(path):
    return path.exists() or path.is_symlink()


def plan(root):
    """List generated/protected paths; never mutates."""
    root = Path(root).resolve()
    rows = []
    for relative in GENERATED:
        path = _full(root, relative)
        if _exists(path):
            rows.append({"path": relative, "kind": "generated",
                         "action": "delete" if _within(root, path) else "refuse"})
    for relative in PROTECTED:
        path = _full(root, relative)
        if _exists(path):
            rows.append({"path": relative, "kind": "protected", "action": "keep",
                         "reason": "project truth"})
    return {
        "root": str(root),
        "rows": rows,
    }


def apply(root):
    """Delete generated paths; keep protected paths."""
    root = Path(root).resolve()
    report = plan(root)
    refused = [row["path"] for row in report["rows"] if row["action"] == "refuse"]
    if refused:
        return None, ("REFUSED: target(s) outside the root: %s"
                      % ", ".join(refused))
    deleted, kept = [], []
    for row in report["rows"]:
        relative = row["path"]
        path = _full(root, relative)
        if row["action"] != "delete":
            kept.append(relative)
            continue
        if not _within(root, path):
            return None, "REFUSED: target outside the root: %s" % relative
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)
        deleted.append(relative)
    return {"deleted": deleted, "kept": kept, "root": str(root)}, None


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="osp_cleanup",
        description="Remove generated legacy paths; protect project truth.")
    parser.add_argument("action", choices=("plan", "apply"), nargs="?",
                        default="plan")
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.action == "plan":
        report = plan(args.root)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, sort_keys=True))
        else:
            print("cleanup plan: %s" % report["root"])
            for row in report["rows"]:
                detail = row["action"]
                if row.get("reason"):
                    detail += " (%s)" % row["reason"]
                print("  %-7s %-10s %s" % (detail, row["kind"], row["path"]))
        return 0
    result, error = apply(args.root)
    if error:
        print(error, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    else:
        print("cleanup applied: %d deleted, %d kept"
              % (len(result["deleted"]), len(result["kept"])))
        for path in result["deleted"]:
            print("  deleted %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
