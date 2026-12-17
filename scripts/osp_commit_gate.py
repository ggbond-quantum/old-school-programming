#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""OSP commit gate — a file-based replacement for the server commit API.

A role writes ``.osp/commit-request.json`` and the main agent sets
``status: "approved"``. Git hooks call this script:

- pre-commit: require an approved request, non-empty evidence, and staged files
  exactly matching the request;
- commit-msg: require the message to match the request and pass the
  Conventional Commits check (a ``Refs:`` footer when the request has an item);
- post-commit: archive the request under ``.osp/commit-history/`` and derive
  the delivery worklog record + kanban done note (best-effort, idempotent).

Standard library only. The gate fails closed for a missing or invalid request.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUEST = ".osp/commit-request.json"
HISTORY = ".osp/commit-history"


class GateError(Exception):
    """A refusal the hook prints and exits 1 on."""


def _norm(paths):
    """Normalize request/staged paths to sorted posix relative paths."""
    normalized = set()
    for value in paths:
        text = str(value).strip().replace("\\", "/")
        while text.startswith("./"):
            text = text[2:]
        if not text:
            continue
        if text.startswith("/") or (len(text) > 1 and text[1] == ":"):
            raise GateError(
                f"OSP_COMMIT_GATE: request paths must be project-relative: {text}")
        normalized.add(text)
    return sorted(normalized)


def read_request(root):
    """Load and minimally validate the pending request."""
    path = Path(root) / REQUEST
    if not path.is_file():
        raise GateError(
            "OSP_COMMIT_GATE: no .osp/commit-request.json. Write the role, "
            "session, message, files, and evidence, then set status=approved.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise GateError(f"OSP_COMMIT_GATE: unreadable request: {exc}")
    if not isinstance(data, dict):
        raise GateError("OSP_COMMIT_GATE: request must be a JSON object")
    return data


def staged_files(root):
    """Return the exact staged path set, relative to the repository root."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "diff", "--cached", "--name-only", "--"],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise GateError(f"OSP_COMMIT_GATE: cannot read staged files: {exc}")
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise GateError(f"OSP_COMMIT_GATE: git diff failed: {detail}")
    return _norm(proc.stdout.splitlines())


def validate_request(data, staged):
    """Validate the approved request against the staged path set."""
    if data.get("status") != "approved":
        raise GateError(
            "OSP_COMMIT_GATE: request is not approved; the main agent must "
            "review the evidence and set status=approved.")
    if not str(data.get("evidence", "")).strip():
        raise GateError("OSP_COMMIT_GATE: request evidence is empty")
    if not str(data.get("message", "")).strip():
        raise GateError("OSP_COMMIT_GATE: request message is empty")
    files = data.get("files")
    if not isinstance(files, list) or not files:
        raise GateError("OSP_COMMIT_GATE: request files must be a non-empty list")
    requested = _norm(files)
    if requested != staged:
        raise GateError(
            "OSP_COMMIT_GATE: staged files do not match the request.\n"
            f"  request: {requested}\n  staged:  {staged}\n"
            "Stage exactly the requested files or update the request and re-approve.")
    return data


def hook_calls_gate(text, stage):
    """True when a hook line actually invokes the gate for ``stage``.

    Commented-out calls and plain mentions (for example ``echo
    osp_commit_gate``) must not make the gate look online.
    """
    text = str(text or "").replace("\\\r\n", " ").replace("\\\n", " ")
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = line.split(" #", 1)[0]
        parts = line.split(None, 1)
        if parts and parts[0].strip("\"'") in ("echo", "printf"):
            continue
        if "osp_commit_gate.py" not in line:
            continue
        if "--stage" not in line or stage not in line:
            continue
        return True
    return False


def pre_commit(root):
    data = read_request(root)
    validate_request(data, staged_files(root))


HEADER_RE = re.compile(
    r"^(feat|fix|refactor|docs|test|chore|perf|build|ci)(\([^)]+\))?!?: .+")
AI_ATTRIBUTION_RE = re.compile(
    r"(?i)(co-authored-by:.*(claude|anthropic|copilot|chatgpt|openai|\bai\b)"
    r"|generated with .*(claude|\bai\b|copilot))")
EMOJI_RANGES = ((0x1F000, 0x1FAFF), (0x2600, 0x27BF), (0x2B00, 0x2BFF),
                (0xFE0F, 0xFE0F))


def check_commit_message(message, item=None):
    """Enforce the Conventional Commits convention (delivery-git.md).

    Returns a list of findings; empty means the message passes. ``item``
    (a kanban id like ``K138``) additionally requires a ``Refs:`` footer
    citing that item. Regression evidence: commits 257f98a / 14a466a used
    ``role: am — ...`` headers, which this check rejects.
    """
    text = str(message)
    findings = []
    lines = text.strip().splitlines()
    header = lines[0].strip() if lines else ""
    if not HEADER_RE.match(header):
        findings.append(
            "header must be 'type(scope): subject' with type in "
            "feat/fix/refactor/docs/test/chore/perf/build/ci")
    if len(header) > 72:
        findings.append(f"header is {len(header)} characters; max 72")
    if header.endswith("."):
        findings.append("header must not end with a period")
    if any(lo <= ord(ch) <= hi for ch in text for lo, hi in EMOJI_RANGES):
        findings.append("no emoji allowed")
    if AI_ATTRIBUTION_RE.search(text):
        findings.append("no AI attribution (Co-Authored-By / Generated with)")
    item = str(item or "").strip()
    if item and not re.search(rf"^Refs: .*\b{re.escape(item)}\b", text, re.M):
        findings.append(f"footer 'Refs: {item}' is required for item {item}")
    return findings


def commit_msg(root, message_file):
    data = read_request(root)
    try:
        actual = Path(message_file).read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise GateError(f"OSP_COMMIT_GATE: cannot read the commit message: {exc}")
    expected = str(data.get("message", "")).strip()
    if actual != expected:
        raise GateError(
            "OSP_COMMIT_GATE: commit message does not match the request.\n"
            f"  request: {expected}\n  actual:  {actual}")
    findings = check_commit_message(actual, data.get("item"))
    if findings:
        raise GateError(
            "OSP_COMMIT_GATE: commit message does not meet the convention:\n  "
            + "\n  ".join(findings))


def derive_delivery(root, data):
    """Derive the worklog record and kanban done note from a consumed request.

    Best-effort: any failure is a stderr warning, never a block. Idempotent
    per (item, commit). The worklog files list is capped at 8 entries; the
    commit-history archive keeps the full list. Nothing is staged — the
    derived state rides the next .osp state batch commit.
    """
    try:
        item = str(data.get("item") or "").strip()
        role = str(data.get("role") or "").strip()
        if not item or not role:
            return
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
        if proc.returncode != 0:
            print("OSP commit gate: cannot resolve HEAD; delivery derivation "
                  "skipped", file=sys.stderr)
            return
        commit = proc.stdout.strip()
        try:
            from scripts import osp_events
        except ImportError:  # hook execution: scripts dir on sys.path
            import osp_events
        if osp_events.evidence_for_commit(root, item, commit):
            return
        osp_events._append_worklog(
            root, role, item,
            "worker-done: " + str(data.get("message") or "").strip(),
            files=list(data.get("files") or [])[:8], commit=commit,
            evidence=str(data.get("evidence") or ""),
            session=str(data.get("session") or ""),
            event="worker-done",
        )
        if osp_events.board_item(root, item) is not None:
            osp_events._set_note(root, item, "done", commit[:7])
    except Exception as exc:
        print(f"OSP commit gate: delivery derivation skipped: {exc}",
              file=sys.stderr)


def post_commit(root):
    """Archive a consumed request; a missing request is a warning, not a block."""
    path = Path(root) / REQUEST
    if not path.is_file():
        print("OSP commit gate: no pending request to archive", file=sys.stderr)
        return
    data = read_request(root)
    history = Path(root) / HISTORY
    history.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    role = str(data.get("role", "role")).replace("/", "-").replace("\\", "-")
    target = history / f"{stamp}-{role}.json"
    suffix = 0
    while target.exists():
        suffix += 1
        if suffix > 9999:
            raise GateError(
                "OSP_COMMIT_GATE: cannot find a unique archive name for "
                f"{stamp}-{role}")
        target = history / f"{stamp}-{role}-{suffix}.json"
    try:
        path.replace(target)
    except OSError as exc:
        raise GateError(f"OSP_COMMIT_GATE: cannot archive the request: {exc}")
    print(f"OSP commit gate: archived {target.relative_to(root).as_posix()}",
          file=sys.stderr)
    derive_delivery(root, data)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_commit_gate",
        description="Validate the file-based OSP commit request.")
    parser.add_argument("--stage", choices=("pre-commit", "commit-msg", "post-commit"),
                        default="pre-commit")
    parser.add_argument("message_file", nargs="?",
                        help="commit message file passed by Git to commit-msg")
    parser.add_argument("--root", default=os.getcwd(),
                        help="repository root (default: current directory)")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    try:
        if args.stage == "pre-commit":
            pre_commit(root)
        elif args.stage == "commit-msg":
            if not args.message_file:
                raise GateError("OSP_COMMIT_GATE: commit-msg needs a message file")
            commit_msg(root, args.message_file)
        else:
            post_commit(root)
    except GateError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
