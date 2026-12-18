#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:dispatch-check — the mechanical placement self-check.

Read-only: verifies the bot's work area before any dispatch or stage work.
Three checks: `project-dir` (`.osp/plan.md` records an existing absolute
`Project dir:`), `branch` (the current branch is the item branch, never
main/master), and `worktree` (the checked directory is a linked git worktree;
with `--worktree`, it equals the receipt path). No git writes, no file edits.

Usage:
  python scripts/osp_dispatch_check.py --item K<n> [--worktree <receipt-path>]
      [--root <path>] [--json]
  Root resolution: --root, else the --worktree receipt, else
  TRAE_PROJECT_DIR, else cwd.

Exit semantics: non-zero when any check fails.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

BRANCH_PREFIXES = ("feat", "fix", "refactor", "exp", "mvp")


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True, timeout=60)


def _check(name, status, detail, **data):
    return {"name": name, "status": status, "detail": detail, "data": data}


def check_project_dir(root):
    plan = Path(root) / ".osp" / "plan.md"
    if not plan.is_file():
        return _check(
            "project-dir", "fail",
            ".osp/plan.md is missing (this is not an OSP checkout: cd to the "
            "brief's Working directory and re-run with --worktree "
            "<receipt-path>)")
    text = plan.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"^Project dir:\s*(.+?)\s*$", text, re.MULTILINE)
    if not match:
        return _check("project-dir", "fail",
                      "no `Project dir:` recorded in .osp/plan.md")
    value = match.group(1)
    directory = Path(value)
    if not directory.is_absolute():
        return _check("project-dir", "fail",
                      "Project dir is not an absolute path: %s" % value)
    if not directory.is_dir():
        return _check("project-dir", "fail",
                      "Project dir does not exist: %s" % value)
    return _check("project-dir", "ok", "Project dir: %s" % value,
                  project_dir=value)


def check_branch(root, item):
    branch = _git(root, "symbolic-ref", "--short", "-q", "HEAD")
    if branch.returncode != 0:
        return _check("branch", "fail", "detached HEAD or not a git repository")
    name = branch.stdout.strip()
    pattern = r"^(%s)/%s-" % ("|".join(BRANCH_PREFIXES), re.escape(item))
    if not re.match(pattern, name):
        return _check("branch", "fail",
                      "branch %s is not the %s item branch" % (name, item),
                      branch=name)
    return _check("branch", "ok", "on item branch %s" % name, branch=name)


def check_worktree(root, receipt=""):
    git_dir = _git(root, "rev-parse", "--absolute-git-dir")
    common_dir = _git(root, "rev-parse", "--git-common-dir")
    if git_dir.returncode != 0 or common_dir.returncode != 0:
        return _check("worktree", "fail", "not a git repository")
    common = Path(common_dir.stdout.strip())
    if not common.is_absolute():
        common = Path(root) / common
    if Path(git_dir.stdout.strip()).resolve() == common.resolve():
        return _check("worktree", "fail",
                      "main checkout, not a linked item worktree")
    if receipt:
        resolved = Path(root).resolve()
        expected = Path(receipt).resolve()
        if resolved != expected:
            return _check("worktree", "fail",
                          "worktree %s does not match the receipt path %s"
                          % (resolved, expected),
                          worktree=str(resolved), receipt=str(expected))
        return _check("worktree", "ok",
                      "linked worktree matches the receipt path",
                      worktree=str(resolved))
    return _check("worktree", "ok", "linked item worktree",
                  worktree=str(Path(root).resolve()))


def check(root, item, receipt=""):
    root = Path(root).resolve()
    checks = [
        check_project_dir(root),
        check_branch(root, item),
        check_worktree(root, receipt),
    ]
    summary = {
        "ok": sum(1 for item_ in checks if item_["status"] == "ok"),
        "fail": sum(1 for item_ in checks if item_["status"] == "fail"),
    }
    return {"item": item, "checks": checks, "summary": summary}


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="osp_dispatch_check",
        description="Run the read-only dispatch placement self-check.")
    parser.add_argument("--item", required=True,
                        help="work item id, e.g. K123")
    parser.add_argument("--worktree", default="",
                        help="the orca worktree create receipt path")
    parser.add_argument("--root", default="",
                        help="check root (default: --worktree receipt, "
                             "TRAE_PROJECT_DIR, then cwd)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if not re.match(r"^K\d+$", args.item):
        print("REFUSED: --item must look like K<n>", file=sys.stderr)
        return 1
    root = (args.root or args.worktree
            or os.environ.get("TRAE_PROJECT_DIR") or ".")
    report = check(root, args.item, receipt=args.worktree)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    else:
        print("dispatch-check: %d ok / %d fail"
              % (report["summary"]["ok"], report["summary"]["fail"]))
        for item_ in report["checks"]:
            print("  %-12s %-4s %s" % (item_["name"], item_["status"],
                                       item_["detail"]))
    return 1 if report["summary"]["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
