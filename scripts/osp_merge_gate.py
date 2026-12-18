#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:merge-gate — the local branch merge gate.

The worker's branch must already pass the commit gate. This gate checks the
branch, the AM first pass (scope, files, worklog evidence, conflicts, clean
main), and a mandatory approved merge ticket, then merges with --no-ff and
records the merge event. It never merges without a ticket.

No PR-hosted merge: this project merges local branches only.

Usage:
  python scripts/osp_merge_gate.py check --item K41 --branch feat/x \
      --commit abc1234 --ticket D3 --message "chore(merge): land K41 ..." \
      --scope scripts/ --scope tests/
  python scripts/osp_merge_gate.py merge ... (same arguments)

Exit semantics: a refusal exits 1 with a REFUSED: line; a pass exits 0.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

try:
    from scripts import osp_commit_gate, osp_events
except ImportError:  # direct execution: python scripts/osp_merge_gate.py
    import osp_commit_gate
    import osp_events

HOOKS = ("pre-commit", "commit-msg", "post-commit")


def _git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, timeout=120,
    )


def _clean_main(root, main):
    current = _git(root, "symbolic-ref", "--short", "-q", "HEAD")
    if current.returncode != 0:
        return False, "detached HEAD; checkout %s before merging" % main
    if current.stdout.strip() != main:
        return False, ("current branch is %r, not %s; checkout %s before merging"
                       % (current.stdout.strip(), main, main))
    status = _git(root, "status", "--porcelain", "--untracked-files=no")
    if status.returncode != 0:
        return False, "cannot read the worktree status: %s" % status.stderr.strip()
    if status.stdout.strip():
        return False, ("the %s worktree has uncommitted tracked changes; commit "
                       "or discard them before merging" % main)
    return True, ""


def gate_online(root):
    """The commit gate is online when all three Git hooks call it."""
    hooks = _git(root, "rev-parse", "--git-path", "hooks")
    if hooks.returncode != 0:
        return False, "cannot locate the Git hooks directory"
    hooks_dir = Path(hooks.stdout.strip())
    if not hooks_dir.is_absolute():
        hooks_dir = Path(root) / hooks_dir
    for name in HOOKS:
        path = hooks_dir / name
        if not path.is_file():
            return False, "%s hook is missing" % name
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            return False, "cannot read the %s hook: %s" % (name, exc)
        if not osp_commit_gate.hook_calls_gate(text, name):
            return False, "%s hook does not call osp_commit_gate" % name
    return True, ""


def _in_scope(path, prefixes):
    for prefix in prefixes:
        text = str(prefix).strip().replace("\\", "/")
        while text.startswith("./"):
            text = text[2:]
        text = text.rstrip("/")
        if text and (path == text or path.startswith(text + "/")):
            return True
    return False


def _resolve_main(root, main):
    """Use the requested branch, else main, else master, else the current branch."""
    if main:
        return main
    for candidate in ("main", "master"):
        found = _git(root, "rev-parse", "--verify", candidate + "^{commit}")
        if found.returncode == 0:
            return candidate
    current = _git(root, "symbolic-ref", "--short", "-q", "HEAD")
    if current.returncode == 0 and current.stdout.strip():
        return current.stdout.strip()
    return ""


def _ticket_base(record, ticket):
    """Return the single ``base:<sha>`` evidence from an approved merge ticket."""
    bases = []
    for entry in record.get("evidence") or []:
        text = str(entry).strip()
        if not text.startswith("base:"):
            continue
        value = text[5:].strip()
        if value:
            bases.append(value.lower())
    unique = sorted(set(bases))
    if not unique:
        return None, ("REFUSED: merge ticket %s records no base:<sha>; record "
                      "the integration head at the first pass" % ticket)
    if len(unique) > 1:
        return None, ("REFUSED: merge ticket %s records conflicting base "
                      "evidence: %s" % (ticket, ", ".join(unique)))
    return unique[0], None


def check(root, item, branch, commit, ticket, message, scope, main=""):
    """Run the first pass; return (report, None) or (None, refusal)."""
    root = Path(root).resolve()
    for name, value in (("item", item), ("branch", branch), ("commit", commit),
                        ("ticket", ticket), ("message", message)):
        if not str(value or "").strip():
            return None, "REFUSED: merge gate needs --%s" % name
    if not scope:
        return None, ("REFUSED: merge gate needs at least one --scope prefix "
                      "from the brief")

    repo = _git(root, "rev-parse", "--git-dir")
    if repo.returncode != 0:
        return None, "REFUSED: %s is not a Git repository" % root
    main = _resolve_main(root, main)
    if not main:
        return None, "REFUSED: cannot resolve the integration branch; pass --main"
    if branch == main:
        return None, "REFUSED: cannot merge %s into itself" % main
    main_sha_result = _git(root, "rev-parse", "--verify", main + "^{commit}")
    if main_sha_result.returncode != 0:
        return None, "REFUSED: main branch %r not found" % main
    main_sha = main_sha_result.stdout.strip()
    branch_sha_result = _git(root, "rev-parse", "--verify", branch + "^{commit}")
    if branch_sha_result.returncode != 0:
        return None, "REFUSED: branch %r not found" % branch
    branch_sha = branch_sha_result.stdout.strip()
    ahead = _git(root, "rev-list", "--count", "%s..%s" % (main, branch))
    if ahead.returncode != 0:
        return None, "REFUSED: cannot compare %s with %s" % (branch, main)
    if int(ahead.stdout.strip() or "0") == 0:
        return None, "REFUSED: branch %s is not ahead of %s" % (branch, main)

    full = _git(root, "rev-parse", "--verify", commit + "^{commit}")
    if full.returncode != 0:
        return None, "REFUSED: commit %r not found" % commit
    full = full.stdout.strip()
    on_branch = _git(root, "merge-base", "--is-ancestor", full, branch)
    if on_branch.returncode != 0:
        return None, ("REFUSED: commit %s is not on branch %s"
                      % (commit, branch))
    after = _git(root, "rev-list", "--no-merges", "--first-parent",
                 "%s..%s" % (full, branch))
    if after.returncode != 0:
        return None, ("REFUSED: cannot compare the evidenced commit with %s"
                      % branch)
    after_commits = [line.strip() for line in after.stdout.splitlines()
                     if line.strip()]
    # Trailing .osp-only state folds may follow the evidenced commit (K144):
    # the commit gate's post-commit derivation always dirties .osp, and the
    # item-less fold that carries it is state, not content. Any content
    # commit after the evidenced commit still refuses.
    strays = []
    for sha in after_commits:
        names = _git(root, "show", "--name-only", "--pretty=format:", sha)
        paths = [p.replace("\\", "/").strip()
                 for p in names.stdout.splitlines() if p.strip()]
        if names.returncode != 0 or any(
                not p.startswith(".osp/") for p in paths):
            strays.append(sha)
    if strays:
        listing = ", ".join(sha[:8] for sha in strays[:5])
        if len(strays) > 5:
            listing += "…"
        return None, (
            "REFUSED: branch %s (head %s) has %d content commit(s) after the "
            "evidenced commit %s: %s; record worker-done for the final commit "
            "or remove them before the merge (.osp-only state folds are allowed)"
            % (branch, branch_sha[:12], len(strays), commit, listing))

    online, detail = gate_online(root)
    if not online:
        return None, "REFUSED: gate offline: %s" % detail
    item_row = osp_events.board_item(root, item)
    if item_row is None:
        return None, "REFUSED: work item %s is not on the board" % item
    record, error = osp_events.approved_merge_ticket(
        root, ticket, item=item, branch=branch, message=message)
    if error:
        return None, error
    base, error = _ticket_base(record, ticket)
    if error:
        return None, error
    if not main_sha.lower().startswith(base):
        return None, (
            "REFUSED: stale base: merge ticket %s records %s, but %s is at %s; "
            "refresh, re-run the verification and the first pass, and "
            "re-approve" % (ticket, base, main, main_sha))
    evidence = osp_events.evidence_for_commit(root, item, full)
    if evidence is None:
        return None, ("REFUSED: no worklog evidence for commit %s; the commit "
                      "gate is not proven" % commit)

    diff = _git(root, "diff", "--name-only", "%s...%s" % (main, branch))
    if diff.returncode != 0:
        return None, "REFUSED: cannot read the branch diff: %s" % diff.stderr.strip()
    files = [line.strip().replace("\\", "/")
             for line in diff.stdout.splitlines() if line.strip()]
    if not files:
        return None, "REFUSED: branch %s has no changes against %s" % (branch, main)
    outside = [path for path in files if not _in_scope(path, scope)]
    if outside:
        return None, ("REFUSED: %d file(s) outside the brief scope: %s"
                      % (len(outside), ", ".join(outside[:5])))

    conflicts = _git(root, "merge-tree", "--write-tree", main, branch)
    if conflicts.returncode == 1:
        return None, ("REFUSED: merge conflicts between %s and %s; resolve them "
                      "on the branch before the ticket" % (main, branch))
    if conflicts.returncode != 0:
        return None, ("REFUSED: conflict check failed: %s"
                      % (conflicts.stderr or conflicts.stdout).strip())

    clean, detail = _clean_main(root, main)
    if not clean:
        return None, "REFUSED: " + detail

    report = {
        "item": item,
        "branch": branch,
        "main": main,
        "commit": full,
        "files": files,
        "ticket": ticket,
        "base": base,
        "message": message,
        "evidence": str(evidence.get("evidence")),
        "checks": ["commit-gate", "branch-ahead", "ticket-approved",
                   "base-current", "scope", "conflicts", "clean-main"],
    }
    return report, None


def merge(root, item, branch, commit, ticket, message, scope, main=""):
    """Check, merge with --no-ff, then record the merge event."""
    report, error = check(root, item, branch, commit, ticket, message, scope,
                          main=main)
    if error:
        return None, error
    root = Path(root).resolve()
    main = report["main"]
    row = osp_events.board_item(root, item) or {}
    request_path = root / ".osp" / "commit-request.json"
    previous = request_path.read_bytes() if request_path.is_file() else None
    request_path.write_text(json.dumps({
        "role": "am",
        "item": item,
        "session": row.get("primary_doc") or "",
        "message": message,
        "files": report["files"],
        "evidence": "merge gate: %s approved" % ticket,
        "status": "approved",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    merged = _git(root, "merge", "--no-ff", branch, "-m", message)
    if merged.returncode != 0:
        if previous is None:
            request_path.unlink(missing_ok=True)
        else:
            request_path.write_bytes(previous)
        return None, ("REFUSED: git merge failed: %s"
                      % (merged.stderr or merged.stdout).strip())
    merge_commit = _git(root, "rev-parse", "HEAD").stdout.strip()
    report["merge_commit"] = merge_commit
    result, record_error = osp_events.apply(
        root, "merge", item=item, role="am", branch=branch, main=main,
        merge_commit=merge_commit, ticket=ticket, session="",
        evidence="merge gate: %s approved" % ticket,
    )
    report["record"] = result
    if record_error:
        return report, ("REFUSED: merge succeeded (%s) but recording failed: %s"
                        % (merge_commit, record_error))
    return report, None


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="osp_merge_gate",
        description="Enforce the local branch merge gate.")
    parser.add_argument("action", choices=("check", "merge"))
    parser.add_argument("--item", required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--message", required=True)
    parser.add_argument("--scope", action="append", required=True)
    parser.add_argument("--main", default="",
                        help="integration branch (default: main, else master)")
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    args = parser.parse_args(argv)

    action = check if args.action == "check" else merge
    report, error = action(
        args.root, args.item, args.branch, args.commit, args.ticket,
        args.message, args.scope, main=args.main,
    )
    if error:
        print(error, file=sys.stderr)
        return 1
    if args.action == "merge":
        print("PASS: merged %s into %s (%s)"
              % (report["branch"], report["main"], report["merge_commit"]))
    else:
        print("PASS: %s %s -> %s" % (report["item"], report["branch"],
                                     report["main"]))
        print("  commit:  %s" % report["commit"])
        print("  files:   %d (%s)" % (len(report["files"]),
                                      ", ".join(report["files"][:5])))
        print("  evidence: %s" % report["evidence"])
        print("  ticket:  %s approved" % report["ticket"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
