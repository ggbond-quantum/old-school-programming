#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Resolve role documents, the role worklog, and the OSP bundle root.

Role documents (SOUL.md + SKILL.md) live only in the OSP bundle's
``roles/<id>/``; a project's ``.osp/roles/<id>/`` holds the worklog ledger and
never the package, and a project-level ``roles/`` directory is not part of the
contract. The brief gates on the worklog's existence; events gate on the
bundle package. The bundle root comes from ``.osp/install.json`` ``osp_root``
when installed, else this script's parent directory.

Standard library only.
"""

import json
import re
from pathlib import Path

ROLE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
FILES = ("SOUL.md", "SKILL.md")


def _read(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def bundle_root(root):
    """The OSP bundle root that ships the canonical role packages."""
    try:
        data = json.loads(_read(Path(root) / ".osp" / "install.json"))
    except ValueError:
        data = None
    recorded = data.get("osp_root") if isinstance(data, dict) else None
    if isinstance(recorded, str) and recorded.strip():
        candidate = Path(recorded)
        if (candidate / "roles").is_dir():
            return candidate
    shipped = Path(__file__).resolve().parents[1]
    if (shipped / "roles").is_dir():
        return shipped
    return None


def has_worklog(root, role):
    """Whether this project has a worklog ledger for the role."""
    return (Path(root) / ".osp" / "roles" / role / "worklog.jsonl").is_file()


def package(root, role):
    """The bundle's role package, or None when the bundle lacks a complete one.

    Documents are content, never a gate: a missing or empty file yields None
    instead of a refusal.
    """
    bundle = bundle_root(root)
    if bundle is None:
        return None
    directory = bundle / "roles" / role
    soul = _read(directory / "SOUL.md")
    skill = _read(directory / "SKILL.md")
    if not soul.strip() or not skill.strip():
        return None
    return {"id": role, "soul": soul, "skill": skill,
            "bundle": bundle.as_posix()}


def resolve(root, role):
    """Return (package, error) for the events gate; package is None on error."""
    if not ROLE_ID.match(role or ""):
        return None, "REFUSED: invalid role id %r" % role
    found = package(root, role)
    if found is None:
        return None, ("REFUSED: role package roles/%s/ is missing from the "
                      "OSP bundle" % role)
    return found, None
