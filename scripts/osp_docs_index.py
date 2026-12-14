#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:docs-index — rebuild or check the derived document index.

The index is a cache: docs/** is the truth. Stdlib only; deterministic output.

Usage:
  python scripts/osp_docs_index.py rebuild [--root <repo>]
  python scripts/osp_docs_index.py check [--root <repo>]
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

DOC_DIRS = ("prd", "trd", "specs", "adr", "algorithms", "plans", "sad", "meetings")
INDEX_REL = Path(".osp") / "docs" / "index.jsonl"


def parse_front_matter(text):
    """Return the simple key/value front-matter block, or None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None
    data = {}
    for line in lines[1:end]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if value == "" or value.lower() == "null":
            value = None
        data[key] = value
    return data


def _entry(root, path, text):
    rel = path.relative_to(root).as_posix()
    fm = parse_front_matter(text)
    is_sad = rel.startswith("docs/sad/")
    if fm is None:
        doc_id = "legacy:" + rel
        doc_type = "legacy"
        work_item = None
        status = "legacy"
        supersedes = None
        owner = None
        created = None
    else:
        doc_id = fm.get("id") or ("invalid:" + rel)
        doc_type = fm.get("type") or "unknown"
        work_item = fm.get("work_item")
        status = fm.get("status") or "unknown"
        supersedes = fm.get("supersedes")
        owner = fm.get("owner")
        created = fm.get("created")
    if is_sad:
        doc_id = "sad:" + rel
        doc_type = (fm or {}).get("type") or "sad"
        work_item = None
        status = "living"
        supersedes = None
        owner = None
        created = None
    entry = {
        "ts": created,
        "event": "created",
        "doc": rel,
        "doc_id": doc_id,
        "work_item": work_item,
        "type": doc_type,
        "status": status,
        "supersedes": supersedes,
        "owner": owner,
        "created": created,
        "rev": "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }
    if is_sad:
        entry["version"] = (fm or {}).get("version")
        entry["applies_to"] = (fm or {}).get("applies_to")
    return entry


def scan_docs(root):
    """Collect index entries for every Markdown file under the doc dirs."""
    root = Path(root).resolve()
    entries = []
    for dirname in DOC_DIRS:
        directory = root / "docs" / dirname
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.md")):
            if path.name == "README.md":
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            entries.append(_entry(root, path, text))
    entries.sort(key=lambda e: e["doc"])
    return entries


def expected_text(root):
    lines = [
        json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        for entry in scan_docs(root)
    ]
    return "\n".join(lines) + ("\n" if lines else "")


def rebuild(root):
    root = Path(root).resolve()
    path = root / INDEX_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    text = expected_text(root)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def check(root):
    root = Path(root).resolve()
    path = root / INDEX_REL
    expected = expected_text(root)
    if not path.is_file():
        if expected.strip():
            print("index: MISSING %s" % INDEX_REL.as_posix(), file=sys.stderr)
            return 1
        print("index: OK (no documents to index)")
        return 0
    actual = path.read_text(encoding="utf-8")
    if actual != expected:
        print("index: DRIFT %s (run rebuild)" % INDEX_REL.as_posix(), file=sys.stderr)
        return 1
    print("index: OK (%d entries)" % len(expected.splitlines()))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="osp_docs_index")
    parser.add_argument("action", choices=("rebuild", "check"))
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    if args.action == "rebuild":
        path = rebuild(args.root)
        print("index: rebuilt %s" % path)
        return 0
    return check(args.root)


if __name__ == "__main__":
    sys.exit(main())
