#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:extension — validate the declarative OSP extension registry.

`.osp/extensions.json` lists optional software-engineering discipline
extensions. Each entry declares stages, checklist items, document requirements,
and an optional skill. Nothing executes: the validator only checks the contract
and the ids enabled in `.osp/plan.md`.

Usage:
  python scripts/osp_extension.py check [--root <repo>]
  python scripts/osp_extension.py list  [--root <repo>]
"""

import argparse
import json
import re
import sys
from pathlib import Path

REGISTRY_REL = Path(".osp") / "extensions.json"
PLAN_REL = Path(".osp") / "plan.md"
STAGES = ("framing", "specify", "architecture", "execute", "review",
          "accept", "close")
ENFORCEMENT = ("advisory", "required")
ID_RE = re.compile(r"^[a-z][a-z0-9-]*$")
ALLOWED_KEYS = {"id", "title", "stages", "skill", "checks", "documents",
                "enforcement", "notes"}


class RegistryError(Exception):
    """A schema or activation error the CLI reports."""


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RegistryError(f"cannot read {path.name}: {exc}")


def _require_text(value, field, errors, entry_id="?"):
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{entry_id}: {field} must be a non-empty string")
        return False
    return True


def _validate_skill(root, value, entry_id, errors):
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{entry_id}: skill must be a non-empty path")
        return
    text = value.strip().replace("\\", "/")
    if text.startswith("/") or (len(text) > 1 and text[1] == ":"):
        errors.append(f"{entry_id}: skill must be repository-relative: {text}")
        return
    if ".." in text.split("/"):
        errors.append(f"{entry_id}: skill must stay inside the repository: {text}")
        return
    path = root / text
    if path.name != "SKILL.md" or not path.is_file():
        errors.append(f"{entry_id}: skill must be an existing SKILL.md: {text}")


def _validate_documents(value, entry_id, errors):
    if not isinstance(value, list) or not 1 <= len(value) <= 8:
        errors.append(f"{entry_id}: documents must be a list of 1-8 objects")
        return
    for index, item in enumerate(value, 1):
        if not isinstance(item, dict):
            errors.append(f"{entry_id}: documents[{index}] must be an object")
            continue
        unknown = sorted(set(item) - {"glob", "required_sections"})
        if unknown:
            errors.append(
                f"{entry_id}: documents[{index}] unknown keys: "
                f"{', '.join(unknown)}")
        glob = item.get("glob")
        if not isinstance(glob, str) or not glob.strip():
            errors.append(f"{entry_id}: documents[{index}].glob is empty")
        sections = item.get("required_sections")
        if not isinstance(sections, list) or not 1 <= len(sections) <= 8:
            errors.append(
                f"{entry_id}: documents[{index}].required_sections must be 1-8")
            continue
        for heading in sections:
            if not isinstance(heading, str) or not heading.startswith("## "):
                errors.append(
                    f"{entry_id}: documents[{index}] sections must start '## '")


def _validate_entry(root, index, entry, seen, errors):
    if not isinstance(entry, dict):
        errors.append(f"extensions[{index}] must be an object")
        return
    unknown = sorted(set(entry) - ALLOWED_KEYS)
    if unknown:
        errors.append(f"extensions[{index}]: unknown keys: {', '.join(unknown)}")
    entry_id = entry.get("id")
    if not isinstance(entry_id, str) or not ID_RE.match(entry_id):
        errors.append(
            f"extensions[{index}]: id must match ^[a-z][a-z0-9-]*$")
        entry_id = f"extensions[{index}]"
    elif entry_id in seen:
        errors.append(f"{entry_id}: duplicate id")
    else:
        seen.add(entry_id)

    _require_text(entry.get("title"), "title", errors, entry_id)
    stages = entry.get("stages")
    if not isinstance(stages, list) or not stages:
        errors.append(f"{entry_id}: stages must be a non-empty list")
    else:
        if not all(isinstance(stage, str) for stage in stages):
            errors.append(f"{entry_id}: stages must contain strings")
        elif len(set(stages)) != len(stages):
            errors.append(f"{entry_id}: stages contains duplicates")
        for stage in stages:
            if stage not in STAGES:
                errors.append(f"{entry_id}: unknown stage: {stage}")
    enforcement = entry.get("enforcement")
    if enforcement not in ENFORCEMENT:
        errors.append(
            f"{entry_id}: enforcement must be one of {', '.join(ENFORCEMENT)}")
    if "skill" in entry:
        _validate_skill(root, entry["skill"], entry_id, errors)
    if "checks" in entry:
        checks = entry["checks"]
        if not isinstance(checks, list) or not 1 <= len(checks) <= 8:
            errors.append(f"{entry_id}: checks must be a list of 1-8 strings")
        else:
            for check in checks:
                if not isinstance(check, str) or not check.strip():
                    errors.append(f"{entry_id}: checks must be non-empty strings")
    if "documents" in entry:
        _validate_documents(entry["documents"], entry_id, errors)
    if "notes" in entry and not isinstance(entry["notes"], str):
        errors.append(f"{entry_id}: notes must be a string")


def load_registry(root):
    """Return the registry object; a missing file is an empty registry."""
    path = Path(root) / REGISTRY_REL
    if not path.is_file():
        return {"schema_version": 1, "extensions": []}
    data = _read_json(path)
    if not isinstance(data, dict):
        raise RegistryError("registry must be a JSON object")
    return data


def registered_ids(data, root, errors):
    unknown = sorted(set(data) - {"schema_version", "extensions"})
    if unknown:
        errors.append(f"registry: unknown keys: {', '.join(unknown)}")
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    entries = data.get("extensions")
    if not isinstance(entries, list):
        errors.append("extensions must be a list")
        return set()
    seen = set()
    for index, entry in enumerate(entries):
        _validate_entry(Path(root), index, entry, seen, errors)
    return seen


def enabled_ids(root, errors):
    """Parse the single `- Extensions:` line in .osp/plan.md."""
    path = Path(root) / PLAN_REL
    if not path.is_file():
        return set()
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    matches = [line for line in lines if line.lower().startswith("- extensions:")]
    if len(matches) > 1:
        errors.append("plan.md must carry one '- Extensions:' line")
    if not matches:
        return set()
    value = matches[0].split(":", 1)[1].strip()
    if not value or value.lower() == "none":
        return set()
    names = [part.strip() for part in value.split(",") if part.strip()]
    if len(set(names)) != len(names):
        errors.append("plan.md Extensions contains duplicates")
    return set(names)


def check(root):
    """Return (registered, enabled, errors)."""
    root = Path(root).resolve()
    errors = []
    try:
        data = load_registry(root)
    except RegistryError as exc:
        return 0, 0, [str(exc)]
    registered = registered_ids(data, root, errors)
    enabled = enabled_ids(root, errors)
    for name in sorted(enabled - registered):
        errors.append(f"enabled extension is not registered: {name}")
    return len(registered), len(enabled), errors


def command_check(root):
    registered, enabled, errors = check(root)
    if errors:
        print("extensions: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"extensions: OK ({registered} registered, {enabled} enabled)")
    return 0


def command_list(root):
    root = Path(root).resolve()
    errors = []
    try:
        data = load_registry(root)
    except RegistryError as exc:
        print(f"extensions: FAIL\n- {exc}")
        return 1
    registered_ids(data, root, errors)
    enabled = enabled_ids(root, errors)
    if errors:
        print("extensions: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    entries = data.get("extensions", [])
    if not entries:
        print("extensions: none")
        return 0
    for entry in entries:
        state = "enabled" if entry["id"] in enabled else "available"
        print(f"- {entry['id']} [{state}] "
              f"stages={','.join(entry['stages'])} "
              f"enforcement={entry['enforcement']}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_extension",
        description="Validate or list the declarative OSP extension registry.")
    parser.add_argument("command", choices=("check", "list"))
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.command == "check":
        return command_check(root)
    return command_list(root)


if __name__ == "__main__":
    sys.exit(main())
