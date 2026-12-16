#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:worklog — the shared dual-read layer for role worklogs (K68).

Worklog records exist in three generations on disk: the earliest legacy
records (with a `run_id`), the nine-field `session_ref` era, and schema v2
(minute-stamp `date`, `role_id`, `commit`, `orca_session_id`, `spec`,
`worktree_id`). Records are history and are never rewritten or migrated;
every consumer reads them through this module, which normalizes any
generation into the canonical v2 view.

Canonical v2 keys: `date`, `role_id`, `item`, `summary`, `files`, `commit`,
`evidence`, `session`, `spec`, `orca_session_id`, `worktree_id`, `decision`,
`event` (the osp_events event name; older records normalize to "").

Legacy key mapping (resolved here, and only here):
  `commit_hash` -> `commit`            (v2 rename)
  `session_ref` -> `orca_session_id`   (v2 rename)
  `run_id`      -> ignored             (earliest era; kept on disk only)

Usage (library only):
  from scripts import osp_worklog
  for record in osp_worklog.iter_records(path):
      day = osp_worklog.record_day(record)
"""

import json
from pathlib import Path

V2_KEYS = ("date", "role_id", "item", "summary", "files", "commit",
           "evidence", "session", "spec", "orca_session_id",
           "worktree_id", "decision", "event")


def role_id_from_path(path):
    """Derive the role id from a worklog file path (its parent directory)."""
    return Path(path).parent.name


def normalize_record(record, path=None):
    """Return a canonical v2 view of any record generation.

    Legacy `commit_hash` resolves into `commit`, legacy `session_ref` into
    `orca_session_id`, and `date` passes through raw (date-only or
    minute-stamp). Unknown keys from older generations are dropped; nothing
    on disk is ever changed.
    """
    if not isinstance(record, dict):
        return {}
    role = str(record.get("role_id") or "")
    if not role and path is not None:
        role = role_id_from_path(path)
    return {
        "date": str(record.get("date") or ""),
        "role_id": role,
        "item": record.get("item") or "",
        "summary": record.get("summary") or "",
        "files": [str(entry) for entry in (record.get("files") or [])
                  if str(entry).strip()],
        "commit": str(record.get("commit") or record.get("commit_hash") or ""),
        "evidence": record.get("evidence") or "",
        "session": record.get("session") or "",
        "spec": record.get("spec") or "",
        "orca_session_id": str(record.get("orca_session_id")
                               or record.get("session_ref") or ""),
        "worktree_id": record.get("worktree_id") or "",
        "decision": record.get("decision"),
        "event": str(record.get("event") or ""),
    }


def record_day(record):
    """The `YYYY-MM-DD` day key of a record's date (minute-stamp tolerated)."""
    return str(normalize_record(record).get("date") or "")[:10]


def iter_records(path):
    """Yield normalized v2-view records from a worklog JSONL file."""
    path = Path(path)
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            record = json.loads(raw)
        except ValueError:
            continue
        if isinstance(record, dict):
            yield normalize_record(record, path)
