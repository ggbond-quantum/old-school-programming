#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:events — map Orca events to the exact file writes.

Orca events are triggers; files are the truth. The AM is the only writer:

- worker-start -> worklog line with the Orca session id + board note dispatch=<ref>
- worker-done  -> worklog line with summary/files/commit/evidence
- ask          -> within authority: worklog decision; outside: inbox ticket
- escalation   -> worklog line + item blocked + incident ticket
- merge        -> worklog line + board note + docs index refresh

Re-running the same event is idempotent. An unknown event is a refusal
(non-zero exit). The `recover` command rehydrates slots, Orca session ids,
and orphans after an AM restart. Orca is the only execution transport; when
it is unavailable the agent reports the blocker and stops. Worklog records are schema v2 (see skills/osp-workflow/osp-worklog.md); older
generations on disk are read through scripts/osp_worklog.py, never rewritten.

Usage:
  python scripts/osp_events.py worker-start --item K41 --role engineer \
      --run R1 --dispatch w1 --summary "implement the brief"
  python scripts/osp_events.py worker-done --item K41 --role engineer \
      --run R1 --dispatch w1 --summary "brief implemented" \
      --commit abc1234 --evidence "pytest -q -> 84 passed" --file scripts/x.py
  python scripts/osp_events.py ask --item K41 --role engineer \
      --authority outside --question "Which scope?" --option "A" --option "B"
  python scripts/osp_events.py escalation --item K41 --role engineer \
      --summary "blocked on credentials"
  python scripts/osp_events.py merge --item K41 --branch feat/x \
      --merge-commit abc1234 --ticket D3
  python scripts/osp_events.py recover
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    from scripts import osp_board, osp_docs_index, osp_roles, osp_worklog
except ImportError:  # direct execution: python scripts/osp_events.py
    import osp_board
    import osp_docs_index
    import osp_roles
    import osp_worklog

EVENTS = ("worker-start", "worker-done", "ask", "escalation", "merge")
APPROVED = ("approve", "approved", "yes")


def _now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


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


def _append_jsonl(path, record):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def _worklog_path(root, role):
    return Path(root) / ".osp" / "roles" / role / "worklog.jsonl"


def _worklog_records(root, role):
    """The role's worklog records, normalized to the v2 view (read-only)."""
    return list(osp_worklog.iter_records(_worklog_path(root, role)))


def _role_error(root, role):
    """The refusal for an unresolvable role package, or None."""
    return osp_roles.resolve(root, role)[1]


def board_item(root, item):
    """Return the board row for item, or None."""
    for row in osp_board.load(root):
        if row.get("id") == item:
            return row
    return None


def _orca_session_id(run, dispatch, orca_session_id):
    """Resolve the Orca session identifier for a dispatch.

    An explicit Orca session id wins; otherwise the run/dispatch pair builds
    the orca: composite that the dispatch context provides.
    """
    if orca_session_id:
        return orca_session_id.strip()
    if run and dispatch:
        return "orca:run/%s/dispatch/%s" % (run, dispatch)
    return ""


def _set_note(root, item, key, value):
    """Replace the key=<value> token in the row note; keep other tokens."""
    rows = osp_board.load(root)
    for row in rows:
        if row.get("id") != item:
            continue
        note = row.get("note") or ""
        note = re.sub(r"(?<!\S)%s=\S+" % re.escape(key), "", note).strip()
        row["note"] = (note + " " + key + "=" + value).strip()
        osp_board.save(root, rows)
        return True
    return False


def _validate_worklog(event, files, commit, evidence, decision):
    """Refuse malformed delivery facts before they reach the worklog.

    New writes only; records already on disk are history and never migrate.
    """
    entries = list(files or [])
    if len(entries) > 8:
        raise ValueError(
            "REFUSED: worklog files list exceeds 8 entries "
            "(the commit-history archive keeps the full list)")
    for entry in entries:
        text = str(entry)
        if "," in text or "\n" in text or "\r" in text:
            raise ValueError(
                "REFUSED: worklog files entries must be single paths: %r"
                % text)
    normalized, error = _normalize_paths(entries)
    if error:
        raise ValueError(error)
    commit = str(commit or "").strip()
    if commit and not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise ValueError(
            "REFUSED: commit must be 7-40 hex characters: %r" % commit)
    if event == "worker-done" and not str(evidence or "").strip():
        raise ValueError("REFUSED: worker-done needs non-empty evidence")
    if decision is not None and not str(decision).strip():
        raise ValueError("REFUSED: a decision record needs a non-empty decision")
    return normalized


def _is_event_record(record, name, prefix):
    """Match new records by the event field, legacy records by summary prefix."""
    event = record.get("event") or ""
    if event:
        return event == name
    return str(record.get("summary") or "").startswith(prefix)


def _append_worklog(root, role, item, summary, files=None, commit="",
                    evidence="", session="", spec="", orca_session_id="",
                    worktree_id="", decision=None, event=""):
    """Append one schema-v2 worklog record (append-only, never a rewrite).

    Machine fields are auto-filled here: `role_id` derives from the worklog
    file path; `orca_session_id` and `worktree_id` arrive from the dispatch
    context when the caller has one. An empty `item` records as `ad-hoc`.
    Delivery facts are validated first; a violation raises ValueError.
    """
    normalized = _validate_worklog(event, files, commit, evidence, decision)
    record = {
        "date": datetime.now().strftime("%Y-%m-%dT%H:%M"),
        "role_id": osp_worklog.role_id_from_path(_worklog_path(root, role)),
        "item": str(item).strip() or "ad-hoc",
        "summary": summary,
        "files": normalized,
        "commit": commit,
        "evidence": evidence,
        "session": session,
        "spec": spec,
        "orca_session_id": orca_session_id,
        "worktree_id": worktree_id,
        "decision": decision,
        "event": event,
    }
    _append_jsonl(_worklog_path(root, role), record)
    return record


def evidence_for_commit(root, item, commit):
    """Find a worklog record that proves the commit gate for commit."""
    commit = str(commit or "").strip()
    if not commit:
        return None
    for path in sorted((Path(root) / ".osp" / "roles").glob("*/worklog.jsonl")):
        for record in osp_worklog.iter_records(path):
            recorded = record.get("commit") or ""
            if (record.get("item") == item and record.get("evidence")
                    and recorded
                    and (commit.startswith(recorded) or recorded.startswith(commit))):
                return record
    return None


def _normalize_paths(files):
    normalized = []
    for value in files or []:
        text = str(value).strip().replace("\\", "/")
        if not text:
            continue
        if text.startswith("/") or (len(text) > 1 and text[1] == ":"):
            return None, "REFUSED: files must be project-relative: %s" % text
        normalized.append(text)
    return normalized, None


def load_tickets(root):
    """Fold inbox events by ticket id into one record per ticket."""
    folded = {}
    for record in _read_jsonl(Path(root) / ".osp" / "inbox.jsonl"):
        ticket_id = record.get("id")
        if not ticket_id:
            continue
        merged = folded.setdefault(ticket_id, {})
        merged.update(record)
        merged["_last_event"] = record.get("event")
        merged["_last_status"] = record.get("status")
    return folded


def _next_ticket_id(root):
    highest = 0
    for ticket_id in load_tickets(root):
        match = re.fullmatch(r"D(\d+)", ticket_id)
        if match:
            highest = max(highest, int(match.group(1)))
    return "D%d" % (highest + 1)


def _open_ticket(root, item, question):
    for ticket_id, record in load_tickets(root).items():
        if (record.get("item") == item
                and record.get("question") == question
                and record.get("_last_status") == "open"):
            record["id"] = ticket_id
            return record
    return None


def _normalize_options(options):
    normalized = []
    for option in options or []:
        if isinstance(option, dict):
            if option.get("label"):
                normalized.append({
                    "label": str(option["label"]),
                    "summary": str(option.get("summary") or ""),
                    "consequence": str(option.get("consequence") or ""),
                })
        elif str(option).strip():
            text = str(option).strip()
            normalized.append({"label": text, "summary": text, "consequence": ""})
    return normalized


def _open_ticket_event(root, item, ticket_type, question, options,
                       recommendation, evidence, reversibility, default_action,
                       requester):
    ticket_id = _next_ticket_id(root)
    record = {
        "ts": _now(),
        "event": "opened",
        "id": ticket_id,
        "item": item,
        "type": ticket_type,
        "human_required": True,
        "reversibility": reversibility or "two-way",
        "question": question,
        "options": _normalize_options(options),
        "recommendation": recommendation or "answer",
        "evidence": list(evidence or []),
        "blast_radius": "none",
        "deadline": None,
        "default_action": default_action or "block",
        "requester": requester,
        "channel": "am_chat",
        "status": "open",
    }
    _append_jsonl(Path(root) / ".osp" / "inbox.jsonl", record)
    return record


def approved_merge_ticket(root, ticket_id, item=None, branch=None,
                          message=None):
    """Return (ticket, None) only for an approved merge ticket."""
    if not ticket_id:
        return None, "REFUSED: a merge needs an approved merge ticket id"
    record = load_tickets(root).get(ticket_id)
    if record is None:
        return None, "REFUSED: merge ticket %s not found" % ticket_id
    if record.get("type") != "merge":
        return None, ("REFUSED: ticket %s is %r, not a merge ticket"
                      % (ticket_id, record.get("type")))
    if record.get("_last_event") != "answered":
        return None, ("REFUSED: merge ticket %s is %r, not answered"
                      % (ticket_id, record.get("_last_status")))
    if str(record.get("answer") or "").strip().lower() not in APPROVED:
        return None, ("REFUSED: merge ticket %s is not approved (answer=%r)"
                      % (ticket_id, record.get("answer")))
    if item and record.get("item") != item:
        return None, ("REFUSED: merge ticket %s is for %s, not %s"
                      % (ticket_id, record.get("item"), item))
    ticket_branch = str(record.get("merge_branch") or "").strip()
    if not ticket_branch:
        return None, ("REFUSED: merge ticket %s does not record merge_branch"
                      % ticket_id)
    if branch and ticket_branch != branch:
        return None, ("REFUSED: merge ticket %s approves branch %s, not %s"
                      % (ticket_id, ticket_branch, branch))
    ticket_message = record.get("merge_message")
    if not str(ticket_message or "").strip():
        return None, ("REFUSED: merge ticket %s does not record merge_message"
                      % ticket_id)
    if message is not None and ticket_message != message:
        return None, ("REFUSED: merge message does not match the approved ticket "
                      "(ticket: %r)" % ticket_message)
    return record, None


def _apply_worker_start(root, item, role, run, dispatch, orca_session_id,
                        summary, session, evidence, worktree_id=""):
    row = board_item(root, item)
    if row is None:
        return None, "REFUSED: work item %s is not on the board" % item
    if row.get("status") != "doing":
        return None, ("REFUSED: work item %s is %r, not doing"
                      % (item, row.get("status")))
    role_error = _role_error(root, role)
    if role_error:
        return None, role_error
    ref = _orca_session_id(run, dispatch, orca_session_id)
    if not ref:
        return None, "REFUSED: worker-start needs --run/--dispatch or --orca-session-id"
    existing = next((record for record in _worklog_records(root, role)
                     if record.get("item") == item
                     and record.get("orca_session_id") == ref
                     and _is_event_record(record, "worker-start", "worker-start")),
                    None)
    if existing:
        return {"event": "worker-start", "status": "already-recorded",
                "orca_session_id": ref}, None
    text = str(summary or "").strip() or "dispatch"
    record = _append_worklog(
        root, role, item, "worker-start: " + text,
        session=session, orca_session_id=ref, evidence=evidence,
        worktree_id=worktree_id, event="worker-start",
    )
    _set_note(root, item, "dispatch", ref)
    return {"event": "worker-start", "status": "recorded",
            "orca_session_id": ref, "worklog": record}, None


def _apply_worker_done(root, item, role, run, dispatch, orca_session_id,
                       summary, files, commit, evidence):
    if board_item(root, item) is None:
        return None, "REFUSED: work item %s is not on the board" % item
    role_error = _role_error(root, role)
    if role_error:
        return None, role_error
    ref = _orca_session_id(run, dispatch, orca_session_id)
    if not ref:
        return None, "REFUSED: worker-done needs --run/--dispatch or --orca-session-id"
    for name, value in (("summary", summary), ("commit", commit),
                        ("evidence", evidence)):
        if not str(value).strip():
            return None, "REFUSED: worker-done needs a non-empty %s" % name
    normalized, error = _normalize_paths(files)
    if error:
        return None, error
    existing = next((record for record in _worklog_records(root, role)
                     if record.get("item") == item
                     and record.get("orca_session_id") == ref
                     and record.get("commit") == commit
                     and _is_event_record(record, "worker-done", "worker-done")),
                    None)
    if existing:
        return {"event": "worker-done", "status": "already-recorded",
                "orca_session_id": ref, "commit": commit}, None
    record = _append_worklog(
        root, role, item, "worker-done: " + str(summary).strip(),
        files=normalized, commit=commit, evidence=evidence,
        orca_session_id=ref, event="worker-done",
    )
    _set_note(root, item, "done", commit[:12])
    return {"event": "worker-done", "status": "recorded",
            "orca_session_id": ref, "commit": commit, "worklog": record}, None


def _apply_ask(root, item, role, question, authority, answer, options,
               recommendation, evidence, reversibility, default_action):
    if board_item(root, item) is None:
        return None, "REFUSED: work item %s is not on the board" % item
    role_error = _role_error(root, role)
    if role_error:
        return None, role_error
    question = str(question or "").strip()
    if not question:
        return None, "REFUSED: ask needs a question"
    if authority not in ("within", "outside"):
        return None, "REFUSED: ask needs --authority within|outside"
    if authority == "within":
        answer = str(answer or "").strip()
        if not answer:
            return None, "REFUSED: an in-authority ask needs --answer"
        summary = "ask (within authority): " + question
        existing = next((record for record in _worklog_records(root, role)
                         if record.get("item") == item
                         and record.get("summary") == summary
                         and record.get("decision") == answer), None)
        if existing:
            return {"event": "ask", "status": "already-recorded",
                    "ticket": None}, None
        record = _append_worklog(root, role, item, summary, decision=answer,
                                 event="ask")
        return {"event": "ask", "status": "recorded", "ticket": None,
                "worklog": record}, None
    existing = _open_ticket(root, item, question)
    if existing:
        return {"event": "ask", "status": "already-open",
                "ticket": existing["id"]}, None
    options = _normalize_options(options)
    if not options:
        return None, "REFUSED: an outside-authority ask needs at least one option"
    record = _open_ticket_event(
        root, item, "decision", question, options,
        recommendation or "answer", evidence, reversibility, default_action, role,
    )
    return {"event": "ask", "status": "opened", "ticket": record["id"],
            "record": record}, None


def _apply_escalation(root, item, role, summary, options, evidence,
                      reversibility, default_action):
    if board_item(root, item) is None:
        return None, "REFUSED: work item %s is not on the board" % item
    role_error = _role_error(root, role)
    if role_error:
        return None, role_error
    summary = str(summary or "").strip()
    if not summary:
        return None, "REFUSED: escalation needs a summary"
    ticket = _open_ticket(root, item, summary)
    if ticket is None:
        ticket = _open_ticket_event(
            root, item, "incident", summary, options or [],
            "investigate", evidence, reversibility or "two-way",
            default_action or "block", role,
        )
    row = board_item(root, item)
    if row.get("status") != "blocked":
        _, error = osp_board.move(root, item, "blocked")
        if error:
            return None, error
    existing = next((record for record in _worklog_records(root, role)
                     if record.get("item") == item
                     and record.get("summary") == "escalation: " + summary), None)
    if existing is None:
        _append_worklog(root, role, item, "escalation: " + summary,
                        evidence=evidence, decision="escalation",
                        event="escalation")
    return {"event": "escalation", "status": "recorded",
            "ticket": ticket["id"], "blocked": True}, None


def _apply_merge(root, item, role, branch, main, merge_commit, ticket,
                 session, evidence):
    if board_item(root, item) is None:
        return None, "REFUSED: work item %s is not on the board" % item
    if not str(branch or "").strip() or not str(merge_commit or "").strip():
        return None, "REFUSED: merge needs --branch and --merge-commit"
    _, error = approved_merge_ticket(root, ticket, item=item, branch=branch)
    if error:
        return None, error
    existing = next((record for record in _worklog_records(root, role)
                     if record.get("item") == item
                     and record.get("commit") == merge_commit
                     and _is_event_record(record, "merge", "merge ")),
                    None)
    if existing:
        return {"event": "merge", "status": "already-recorded",
                "merge_commit": merge_commit}, None
    record = _append_worklog(
        root, role, item, "merge %s into %s" % (branch, main or "main"),
        commit=merge_commit,
        evidence=evidence or ("merge gate: %s approved" % ticket),
        session=session, decision="merge", event="merge",
    )
    _set_note(root, item, "merge", merge_commit[:12])
    try:
        index_path = osp_docs_index.rebuild(root)
        index_note = index_path.as_posix()
    except OSError as exc:
        return None, "REFUSED: merge recorded but the docs index failed: %s" % exc
    return {"event": "merge", "status": "recorded",
            "merge_commit": merge_commit, "ticket": ticket,
            "worklog": record, "docs_index": index_note}, None


def apply(root, event, item="", role="am", run="", dispatch="",
          orca_session_id="", summary="", session="", files=None, commit="",
          evidence="", question="", authority="", answer="", options=None,
          recommendation="", reversibility="two-way", default_action="block",
          branch="", main="main", merge_commit="", ticket="",
          worktree_id=""):
    """Apply one event to files; return (result, None) or (None, refusal)."""
    root = Path(root).resolve()
    try:
        if event == "worker-start":
            return _apply_worker_start(root, item, role, run, dispatch,
                                       orca_session_id, summary, session,
                                       evidence, worktree_id=worktree_id)
        if event == "worker-done":
            return _apply_worker_done(root, item, role, run, dispatch,
                                      orca_session_id, summary, files, commit,
                                      evidence)
        if event == "ask":
            return _apply_ask(root, item, role, question, authority, answer,
                              options, recommendation, evidence, reversibility,
                              default_action)
        if event == "escalation":
            return _apply_escalation(root, item, role, summary, options,
                                     evidence, reversibility, default_action)
        if event == "merge":
            return _apply_merge(root, item, role, branch, main, merge_commit,
                                ticket, session, evidence)
    except ValueError as exc:
        return None, str(exc)
    return None, ("REFUSED: unknown event %r (use %s)"
                  % (event, " | ".join(EVENTS)))


def recover(root):
    """Rehydrate slots, Orca session ids, and orphans after an AM restart."""
    root = Path(root).resolve()
    refs = []
    for row in osp_board.load(root):
        if row.get("status") not in ("doing", "blocked"):
            continue
        match = re.search(r"(?<!\S)dispatch=(\S+)", row.get("note") or "")
        if match:
            refs.append({"item": row["id"], "orca_session_id": match.group(1)})
    tickets = load_tickets(root)
    open_tickets = sorted(ticket_id for ticket_id, record in tickets.items()
                          if record.get("_last_status") == "open")
    records = []
    roles_dir = root / ".osp" / "roles"
    if roles_dir.is_dir():
        for path in sorted(roles_dir.glob("*/worklog.jsonl")):
            records.extend(osp_worklog.iter_records(path))
    orphans = []
    for ref in refs:
        started = any(record.get("orca_session_id") == ref["orca_session_id"]
                      and _is_event_record(record, "worker-start", "worker-start")
                      for record in records)
        done = any(record.get("orca_session_id") == ref["orca_session_id"]
                   and _is_event_record(record, "worker-done", "worker-done")
                   for record in records)
        if started and not done:
            orphans.append(ref)
    return {
        "slots": {"used": len(open_tickets), "open_tickets": open_tickets},
        "orca_session_ids": refs,
        "orphans": orphans,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_events",
        description="Map Orca events to OSP file writes.")
    parser.add_argument("event", help="worker-start | worker-done | ask | "
                                     "escalation | merge | recover")
    parser.add_argument("--item", default="")
    parser.add_argument("--role", default="am")
    parser.add_argument("--run", default="")
    parser.add_argument("--dispatch", default="")
    parser.add_argument("--orca-session-id", default="")
    parser.add_argument("--worktree-id", default="")
    parser.add_argument("--summary", default="")
    parser.add_argument("--session", default="")
    parser.add_argument("--file", action="append", default=[], dest="files")
    parser.add_argument("--commit", default="")
    parser.add_argument("--evidence", default="")
    parser.add_argument("--question", default="")
    parser.add_argument("--authority", default="")
    parser.add_argument("--answer", default="")
    parser.add_argument("--option", action="append", default=[], dest="options")
    parser.add_argument("--recommendation", default="")
    parser.add_argument("--reversibility", default="two-way")
    parser.add_argument("--default-action", default="block")
    parser.add_argument("--branch", default="")
    parser.add_argument("--main", default="main")
    parser.add_argument("--merge-commit", default="")
    parser.add_argument("--ticket", default="")
    parser.add_argument("--root", default=os.environ.get("TRAE_PROJECT_DIR") or ".")
    args = parser.parse_args(argv)

    if args.event == "recover":
        result = recover(args.root)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    if args.event not in EVENTS:
        print("REFUSED: unknown event %r (use %s | recover)"
              % (args.event, " | ".join(EVENTS)), file=sys.stderr)
        return 2
    if not args.item:
        print("REFUSED: %s needs --item" % args.event, file=sys.stderr)
        return 1
    result, error = apply(
        args.root, args.event, item=args.item, role=args.role,
        run=args.run, dispatch=args.dispatch,
        orca_session_id=args.orca_session_id,
        summary=args.summary, session=args.session,
        files=args.files, commit=args.commit, evidence=args.evidence,
        question=args.question, authority=args.authority, answer=args.answer,
        options=args.options, recommendation=args.recommendation,
        reversibility=args.reversibility, default_action=args.default_action,
        branch=args.branch, main=args.main, merge_commit=args.merge_commit,
        ticket=args.ticket, worktree_id=args.worktree_id,
    )
    if error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
