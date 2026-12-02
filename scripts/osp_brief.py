#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:brief — build a bounded, self-contained worker brief (Phase 3, L1).

The AM reads the role package, the item's primary document, the last five
worklog records, and an optional .osp/context/ excerpt, then emits one Markdown
brief. The brief never copies the repository: only the named files appear, and
an oversized context is refused instead of truncated silently.

Usage:
  python scripts/osp_brief.py --item K41 --role engineer \
      --target "..." --change "..." --constraints "..." \
      --may-edit scripts/ --may-edit tests/ \
      --evidence "uv run pytest -q" \
      [--context .osp/context/architecture.md] \
      [--placement "worktree:../wt-K41"] [--size T-medium] \
      [--out .osp/briefs/K41-engineer.md]

Exit semantics: a refusal exits 1 with a REFUSED: line; success exits 0.
"""

import argparse
import io
import json
import os
import re
import sys
import tomllib
from datetime import datetime
from pathlib import Path

try:
    from scripts import osp_board
except ImportError:  # direct execution: python scripts/osp_brief.py
    import osp_board

MAX_CONTEXT_CHARS = 4000
MAX_BRIEF_CHARS = 24000
MAX_PRIMARY_EXCERPT = 1200
MAX_SUMMARY_CHARS = 160
WORKLOG_TAIL = 5
SIZES = ("T-small", "T-medium", "T-large")
ROLE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def _read(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def _clip(text, limit):
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "\n… [truncated; read the source file for the rest]"


def _role_package(root, role):
    """Load roles/<id>/role.toml + SKILL.md; refuse anything incomplete."""
    if not ROLE_ID.match(role or ""):
        return None, "REFUSED: invalid role id %r" % role
    directory = Path(root) / "roles" / role
    toml_path = directory / "role.toml"
    skill_path = directory / "SKILL.md"
    if not toml_path.is_file() or not skill_path.is_file():
        return None, ("REFUSED: role package roles/%s/ is missing role.toml or SKILL.md"
                      % role)
    toml_text = _read(toml_path)
    skill_text = _read(skill_path)
    if not toml_text.strip() or not skill_text.strip():
        return None, "REFUSED: role package roles/%s/ is empty" % role
    try:
        meta = tomllib.loads(toml_text).get("role", {})
    except tomllib.TOMLDecodeError as exc:
        return None, "REFUSED: roles/%s/role.toml is invalid TOML: %s" % (role, exc)
    return {"id": role, "toml": toml_text, "skill": skill_text, "meta": meta}, None


def _worklog_tail(root, role, limit=WORKLOG_TAIL):
    """The last `limit` parsable worklog records (legacy lines tolerated)."""
    path = Path(root) / ".osp" / "roles" / role / "worklog.jsonl"
    records = []
    if path.is_file():
        for raw in _read(path).splitlines():
            raw = raw.strip()
            if not raw:
                continue
            try:
                record = json.loads(raw)
            except ValueError:
                continue
            if isinstance(record, dict):
                records.append(record)
    return records[-limit:]


def _item_row(root, item):
    for row in osp_board.load(root):
        if row.get("id") == item:
            return row
    return None


def _context_excerpt(root, context):
    """Read a bounded excerpt that must live under .osp/context/."""
    if not context:
        return "", None
    path = Path(context)
    if not path.is_absolute():
        path = Path(root) / path
    path = path.resolve()
    context_root = (Path(root) / ".osp" / "context").resolve()
    try:
        path.relative_to(context_root)
    except ValueError:
        return "", ("REFUSED: context must live under .osp/context/ (got %s)"
                    % context)
    if not path.is_file():
        return "", "REFUSED: context excerpt not found: %s" % context
    text = _read(path).strip()
    if len(text) > MAX_CONTEXT_CHARS:
        return "", ("REFUSED: context excerpt is %d chars (limit %d); pass a "
                    "smaller excerpt" % (len(text), MAX_CONTEXT_CHARS))
    return text, None


def _normalize_edits(may_edit):
    edits = []
    for value in may_edit:
        text = str(value).strip().replace("\\", "/")
        if not text:
            continue
        if text.startswith("/") or (len(text) > 1 and text[1] == ":"):
            return None, ("REFUSED: May edit paths must be project-relative: %s"
                          % text)
        edits.append(text)
    return edits, None


def build(root, item, role, target, change, constraints, may_edit, evidence,
          context="", placement="", size="T-medium", primary_doc=""):
    """Compose the brief; return (markdown, None) or (None, refusal)."""
    root = Path(root).resolve()
    if size not in SIZES:
        return None, ("REFUSED: unknown size %r (use %s)"
                      % (size, " | ".join(SIZES)))
    package, error = _role_package(root, role)
    if error:
        return None, error
    row = _item_row(root, item)
    if row is None:
        return None, "REFUSED: work item %r is not on the board" % item
    if row.get("status") != "doing":
        return None, ("REFUSED: work item %s is %r, not doing"
                      % (item, row.get("status")))
    primary = (primary_doc or row.get("primary_doc") or "").strip()
    primary_text = ""
    if primary:
        path = Path(primary)
        if not path.is_absolute():
            path = root / path
        if not path.is_file():
            return None, "REFUSED: primary document not found: %s" % primary
        primary_text = _read(path)
        if not primary_text.strip():
            return None, "REFUSED: primary document is empty: %s" % primary
    elif size != "T-small":
        return None, ("REFUSED: %s has no primary document (only T-small may "
                      "omit it)" % item)

    missing = [name for name, value in (
        ("target", target), ("change", change), ("done evidence", evidence),
    ) if not str(value).strip()]
    if missing:
        return None, "REFUSED: brief is missing %s" % ", ".join(missing)
    edits, error = _normalize_edits(may_edit)
    if error:
        return None, error
    if not edits:
        return None, "REFUSED: brief needs at least one May edit path"

    excerpt, error = _context_excerpt(root, context)
    if error:
        return None, error

    constraints = str(constraints).strip() or (
        "Follow the repo conventions; change only the May edit paths; no "
        "unrequested refactors; never bypass the commit gate.")
    placement = str(placement).strip() or "worktree: set by the AM"
    tail = _worklog_tail(root, role)
    tail_lines = []
    for record in tail:
        summary = " ".join(str(record.get("summary") or "").split())
        summary = summary[:MAX_SUMMARY_CHARS] + ("…" if len(summary) > MAX_SUMMARY_CHARS else "")
        tail_lines.append("- %s | %s | %s" % (
            record.get("date") or "?",
            summary or "(no summary)",
            record.get("commit_hash") or "-",
        ))
    if not tail_lines:
        tail_lines.append("- (no previous worklog records)")

    meta = package["meta"]
    lines = [
        "# Worker Brief — %s / %s" % (item, role),
        "",
        "> Bounded brief built by `scripts/osp_brief.py` at %s. Do not read the"
        % datetime.now().isoformat(timespec="seconds"),
        "> whole repository: the files named below are the complete working set.",
        "> Ask the AM instead of guessing when something is missing.",
        "",
        "## Task",
        "",
        "- Target: %s" % str(target).strip(),
        "- Change: %s" % str(change).strip(),
        "- Constraints: %s" % constraints,
        "- May edit: %s" % ", ".join(edits),
        "- Done evidence: %s" % str(evidence).strip(),
        "- Placement: %s" % placement,
        "",
        "## Context",
        "",
        "- Primary document: %s" % (primary or "none — T-small"),
        "- Role package: roles/%s/role.toml + roles/%s/SKILL.md" % (role, role),
        "- Worklog: .osp/roles/%s/worklog.jsonl (last %d records)"
        % (role, len(tail)),
    ]
    if primary_text:
        lines += [
            "",
            "### Primary document excerpt (%s)" % primary,
            "",
            _clip(primary_text, MAX_PRIMARY_EXCERPT),
        ]
    lines += ["", "### Recent worklog", ""] + tail_lines
    if excerpt:
        lines += ["", "### Context excerpt (%s)" % context, "", excerpt]
    lines += [
        "",
        "## Role package (role.toml)",
        "",
        "```toml",
        package["toml"].rstrip(),
        "```",
        "",
        "## Role playbook (SKILL.md)",
        "",
        package["skill"].rstrip(),
        "",
        "## Report contract",
        "",
        "Report back to the AM with the summary, files, commit hash, and the",
        "real command output that proves the done evidence. Do not commit",
        "outside the commit gate, do not merge, and do not contact the client.",
        "",
    ]
    brief = "\n".join(lines)
    if len(brief) > MAX_BRIEF_CHARS:
        return None, ("REFUSED: brief is %d chars (limit %d); tighten the "
                      "context or the scope" % (len(brief), MAX_BRIEF_CHARS))
    return brief, None


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        sys.stdout = io.TextIOWrapper(
            sys.stdout.buffer, encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        prog="osp_brief",
        description="Build a bounded, self-contained worker brief.")
    parser.add_argument("--item", required=True)
    parser.add_argument("--role", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--change", required=True)
    parser.add_argument("--constraints", default="")
    parser.add_argument("--may-edit", action="append", default=[])
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--context", default="")
    parser.add_argument("--placement", default="")
    parser.add_argument("--size", default="T-medium")
    parser.add_argument("--primary-doc", default="")
    parser.add_argument("--out", default="")
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    args = parser.parse_args(argv)

    brief, error = build(
        args.root, args.item, args.role, args.target, args.change,
        args.constraints, args.may_edit, args.evidence,
        context=args.context, placement=args.placement, size=args.size,
        primary_doc=args.primary_doc,
    )
    if error:
        print(error, file=sys.stderr)
        return 1
    if args.out:
        path = Path(args.out)
        if not path.is_absolute():
            path = Path(args.root) / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(brief, encoding="utf-8", newline="\n")
        print("brief: wrote %s (%d chars)" % (args.out, len(brief)))
    else:
        sys.stdout.write(brief)
    return 0


if __name__ == "__main__":
    sys.exit(main())
