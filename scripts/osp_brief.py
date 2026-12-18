#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:brief — build a bounded, self-contained worker brief.

The AM reads the role persona (SOUL.md), the item's
primary document, the role's worklog (default last five records, or the
lead-selected records from .osp/context/manifests/<role>.json), and optional
.osp/context/ excerpts, then emits one Markdown brief. The brief never copies
the repository: only the named files appear, and an oversized context is
refused instead of truncated silently.

Placement is required: --placement carries the `orca worktree create`
receipt's absolute path, and the brief renders it as a `## Working directory`
section with a cd-first instruction (Orca opens bot chats in the bot's
default workspace, not the item worktree; see ADR 2026-12-18).

Usage:
  python scripts/osp_brief.py --item K41 --role engineer \
      --target "..." --change "..." --constraints "..." \
      --may-edit scripts/ --may-edit tests/ \
      --evidence "uv run pytest -q" \
      [--context .osp/context/architecture.md] \
      [--context .osp/context/glossary.md] \
      --placement D:/orca/workspaces/proj/K41-widget [--size T-medium] \
      [--out .osp/briefs/K41-engineer.md]

Exit semantics: a refusal exits 1 with a REFUSED: line; success exits 0.
"""

import argparse
import io
import json
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    from scripts import osp_board, osp_roles, osp_worklog
except ImportError:  # direct execution: python scripts/osp_brief.py
    import osp_board
    import osp_roles
    import osp_worklog

MAX_CONTEXT_CHARS = 4000
MAX_BRIEF_CHARS = 24000
MAX_PRIMARY_EXCERPT = 1200
MAX_SUMMARY_CHARS = 160
MAX_SELECTED_RECORDS = 20
MAX_WORKLOG_SECTION_CHARS = 4000
MAX_SELECTED_SUMMARY_CHARS = 400
MAX_SELECTED_RECORD_CHARS = 500
MAX_RECORD_FILES = 8
WORKLOG_TAIL = 5
SIZES = ("T-small", "T-medium", "T-large")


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


def _injection_manifest(root, role):
    """Load .osp/context/manifests/<role>.json; absent or empty means default.

    Returns (selection, error): selection is None when there is nothing to
    inject; otherwise a dict of validated parallel selectors.
    """
    path = Path(root) / ".osp" / "context" / "manifests" / ("%s.json" % role)
    if not path.is_file():
        return None, None
    text = _read(path).strip()
    if not text:
        return None, None
    try:
        payload = json.loads(text)
    except ValueError as exc:
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json is invalid JSON: %s"
                      % (role, exc))
    if not isinstance(payload, dict) or payload.get("role") != role:
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json must be an object "
                      "whose \"role\" is %r" % (role, role))
    if "reads" in payload:
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json no longer supports "
                      "\"reads\"; select worklog records instead" % role)
    selection = payload.get("worklog")
    if selection is None:
        return None, None
    if not isinstance(selection, dict):
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json needs \"worklog\" to "
                      "be an object with optional tail/items/match" % role)
    tail = selection.get("tail")
    items = selection.get("items")
    match = selection.get("match")
    if tail is not None and (not isinstance(tail, int)
                             or isinstance(tail, bool) or tail < 0):
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json needs \"tail\" to be "
                      "a non-negative integer" % role)
    if items is not None and (not isinstance(items, list) or not all(
            isinstance(entry, str) and entry.strip() for entry in items)):
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json needs \"items\" to be "
                      "a list of work-item ids" % role)
    if match is not None and not isinstance(match, str):
        return None, ("REFUSED: injection manifest "
                      ".osp/context/manifests/%s.json needs \"match\" to be "
                      "a substring of a record summary" % role)
    return {"tail": tail, "items": items, "match": match}, None


def _select_worklog(root, role, selection):
    """Apply parallel selectors to the role's worklog; return (records, error).

    Records are normalized through the shared dual-read helper, so legacy
    generations select and render identically to schema v2.
    """
    if selection is None:
        return None, None
    path = Path(root) / ".osp" / "roles" / role / "worklog.jsonl"
    records = list(osp_worklog.iter_records(path))
    tail = selection.get("tail")
    items = selection.get("items")
    match = selection.get("match")
    item_set = {entry.strip() for entry in items} if items else set()
    selected = []
    for index, record in enumerate(records):
        wanted = (
            (tail is not None
             and index >= len(records) - tail and tail > 0)
            or (item_set and str(record.get("item") or "") in item_set)
            or (match is not None and match in str(record.get("summary") or ""))
        )
        if wanted and not any(record is chosen for chosen in selected):
            selected.append(record)
    if not selected:
        return None, ("REFUSED: worklog selection matched 0 records in "
                      ".osp/roles/%s/worklog.jsonl (selectors: %s)"
                      % (role, json.dumps(
                          {key: value for key, value in selection.items()
                           if value is not None})))
    if len(selected) > MAX_SELECTED_RECORDS:
        return None, ("REFUSED: worklog selection matched %d records "
                      "(limit %d); narrow the selectors"
                      % (len(selected), MAX_SELECTED_RECORDS))
    return selected, None


def _render_selected_records(role, records):
    """Render selected records with evidence and a capped Files sub-list.

    Returns (lines, error): error is set when the section exceeds budget.
    """
    lines = []
    budget = 0
    for record in records:
        summary = _clip(str(record.get("summary") or ""),
                        MAX_SELECTED_SUMMARY_CHARS)
        evidence = _clip(str(record.get("evidence") or ""), 300)
        files = [str(entry).strip().replace("\\", "/")
                 for entry in record.get("files") or []
                 if str(entry).strip()]
        block = [
            "- %s | %s | %s%s" % (
                record.get("date") or "?", record.get("item") or "-",
                summary,
                " | commit %s" % record["commit"]
                if record.get("commit") else ""),
        ]
        if evidence:
            block.append("  evidence: %s" % evidence)
        if files:
            block.append("  Files: %s" % ", ".join(files[:MAX_RECORD_FILES]))
            if len(files) > MAX_RECORD_FILES:
                block.append("  (+%d more in .osp/roles/%s/worklog.jsonl)"
                             % (len(files) - MAX_RECORD_FILES, role))
        block_text = "\n".join(block)
        if len(block_text) > MAX_SELECTED_RECORD_CHARS:
            block_text = block_text[:MAX_SELECTED_RECORD_CHARS] + "…"
        budget += len(block_text)
        lines += [block_text, ""]
    if budget > MAX_WORKLOG_SECTION_CHARS:
        return None, ("REFUSED: selected worklog section is %d characters "
                      "(limit %d); narrow the selectors"
                      % (budget, MAX_WORKLOG_SECTION_CHARS))
    return lines, None


def _worklog_tail(root, role, limit=WORKLOG_TAIL):
    """The last `limit` parsable worklog records (legacy lines tolerated)."""
    path = Path(root) / ".osp" / "roles" / role / "worklog.jsonl"
    records = list(osp_worklog.iter_records(path))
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
          contexts=(), placement="", size="T-medium", primary_doc=""):
    """Compose the brief; return (markdown, None) or (None, refusal)."""
    root = Path(root).resolve()
    if size not in SIZES:
        return None, ("REFUSED: unknown size %r (use %s)"
                      % (size, " | ".join(SIZES)))
    if not osp_roles.ROLE_ID.match(role or ""):
        return None, "REFUSED: invalid role id %r" % role
    if not osp_roles.has_worklog(root, role):
        return None, ("REFUSED: role %s has no worklog at "
                      ".osp/roles/%s/worklog.jsonl" % (role, role))
    package = osp_roles.package(root, role)
    selection, error = _injection_manifest(root, role)
    if error:
        return None, error
    selected, error = _select_worklog(root, role, selection)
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

    excerpt_pairs = []
    for context in contexts:
        excerpt, error = _context_excerpt(root, context)
        if error:
            return None, error
        if excerpt:
            excerpt_pairs.append((str(context).strip(), excerpt))

    constraints = str(constraints).strip() or (
        "Follow the repo conventions; change only the May edit paths; no "
        "unrequested refactors; never bypass the commit gate.")
    placement = str(placement).strip()
    if placement.lower().startswith("worktree:"):
        placement = placement[len("worktree:"):].strip()
    if not placement:
        return None, ("REFUSED: brief needs --placement <receipt-path> (the "
                      "orca worktree create path); placement-less dispatch "
                      "is refused")
    placement_path = Path(placement)
    if not placement_path.is_absolute():
        return None, ("REFUSED: --placement must be the absolute receipt "
                      "path, not %s" % placement)
    if not placement_path.is_dir():
        return None, ("REFUSED: --placement is not an existing directory: %s"
                      % placement)
    placement = placement_path.as_posix()
    tail = _worklog_tail(root, role)
    tail_lines = []
    for record in tail:
        summary = " ".join(str(record.get("summary") or "").split())
        summary = summary[:MAX_SUMMARY_CHARS] + ("…" if len(summary) > MAX_SUMMARY_CHARS else "")
        tail_lines.append("- %s | %s | %s" % (
            record.get("date") or "?",
            summary or "(no summary)",
            record.get("commit") or "-",
        ))
    if not tail_lines:
        tail_lines.append("- (no previous worklog records)")

    if package:
        package_line = ("- Role package: roles/%s/SOUL.md"
                        " (from the OSP bundle at %s)"
                        % (role, package["bundle"]))
        soul_text = package["soul"].rstrip()
    else:
        package_line = ("- Role package: unavailable (the OSP bundle has no "
                        "complete roles/%s/)" % role)
        soul_text = (
            "(unavailable: the OSP bundle has no complete roles/%s/)" % role)

    lines = [
        "# Worker Brief — %s / %s" % (item, role),
        "",
        "> Bounded brief built by `scripts/osp_brief.py` at %s. Do not read the"
        % datetime.now().isoformat(timespec="seconds"),
        "> whole repository: the files named below are the complete working set.",
        "> Ask the dispatching lead instead of guessing when something is missing.",
        "",
        "## Working directory",
        "",
        "- Worktree (placement of record): %s" % placement,
        "- Your Orca session may start in the bot's default workspace, not",
        "  this worktree. Run `cd \"%s\"` FIRST, before any other command," % placement,
        "  and run every later command from that directory.",
        "",
        "## Task",
        "",
        "- Target: %s" % str(target).strip(),
        "- Change: %s" % str(change).strip(),
        "- Constraints: %s" % constraints,
        "- May edit: %s" % ", ".join(edits),
        "- Done evidence: %s" % str(evidence).strip(),
        "",
        "## Context",
        "",
        "- Primary document: %s" % (primary or "none — T-small"),
        package_line,
        "- Worklog: .osp/roles/%s/worklog.jsonl (last %d records)"
        % (role, len(tail)),
    ]
    if selected is not None:
        record_lines, error = _render_selected_records(role, selected)
        if error:
            return None, error
        lines += ["", "### Worklog records (lead-selected)", ""] + record_lines
    else:
        lines += ["", "### Recent worklog", ""] + tail_lines
    if primary_text:
        lines += [
            "",
            "### Primary document excerpt (%s)" % primary,
            "",
            _clip(primary_text, MAX_PRIMARY_EXCERPT),
        ]
    for context, excerpt in excerpt_pairs:
        lines += ["", "### Context excerpt (%s)" % context, "", excerpt]
    lines += [
        "",
        "## Role soul (SOUL.md)",
        "",
        soul_text,
        "",
        "## Report contract",
        "",
        "Report back to the dispatching lead with the summary, files, and the",
        "real command output that proves the done evidence. Do not commit, do",
        "not merge, and do not contact the client unless the delivery PM asks",
        "you to prepare a round it will present.",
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
    parser.add_argument("--context", action="append", default=[])
    parser.add_argument("--placement", default="",
                        help="required: the absolute orca worktree create "
                             "receipt path (the brief's Working directory)")
    parser.add_argument("--size", default="T-medium")
    parser.add_argument("--primary-doc", default="")
    parser.add_argument("--out", default="")
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    args = parser.parse_args(argv)

    brief, error = build(
        args.root, args.item, args.role, args.target, args.change,
        args.constraints, args.may_edit, args.evidence,
        contexts=args.context, placement=args.placement, size=args.size,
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
