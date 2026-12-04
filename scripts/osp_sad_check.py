#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:sad-check — verify the SAD type and version contract.

Every Markdown file under ``docs/sad/`` must carry ``type: sad`` and one
``version`` / ``applies_to`` pair, and that pair must match the shipped software
version. This is a release check, not a per-commit gate.

Usage:
  python scripts/osp_sad_check.py [--root <repo>]
"""

import argparse
import re
import sys
from pathlib import Path

try:
    from scripts import osp_docs_index
    from scripts.version import VERSION
except ImportError:  # direct execution: python scripts/osp_sad_check.py
    import osp_docs_index
    from version import VERSION

SAD_REL = Path("docs") / "sad"
INDEX_REL = "docs/sad/index.md"


def read_version(root):
    """Read the software version from the target repo, or the shipped constant."""
    path = Path(root) / "scripts" / "version.py"
    if path.is_file():
        match = re.search(
            r'^\s*VERSION\s*=\s*["\']([^"\']+)["\']',
            path.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        if match:
            return match.group(1)
    return VERSION


def scan(root):
    """Return ``(relative_path, text)`` for every SAD document."""
    root = Path(root).resolve()
    directory = root / SAD_REL
    if not directory.is_dir():
        return []
    return [
        (path.relative_to(root).as_posix(), path.read_text(encoding="utf-8"))
        for path in sorted(directory.rglob("*.md"))
        if path.name != "README.md"
    ]


def check(root, expected=None):
    """Return a list of contract problems; an empty list means the SAD is valid."""
    root = Path(root).resolve()
    expected = expected or read_version(root)
    directory = root / SAD_REL
    if not directory.is_dir():
        return ["missing docs/sad/"]
    files = scan(root)
    if not files:
        return ["docs/sad/ has no Markdown files"]

    problems = []
    if not any(relative == INDEX_REL for relative, _ in files):
        problems.append("missing %s" % INDEX_REL)

    pairs = set()
    for relative, text in files:
        fields = osp_docs_index.parse_front_matter(text)
        if fields is None:
            problems.append("%s: missing front-matter" % relative)
            continue
        doc_type = fields.get("type")
        version = fields.get("version")
        applies_to = fields.get("applies_to")
        if doc_type != "sad":
            problems.append(
                "%s: type must be 'sad' (got %r)" % (relative, doc_type))
        if not version:
            problems.append("%s: missing version" % relative)
        if not applies_to:
            problems.append("%s: missing applies_to" % relative)
        if version and applies_to and version != applies_to:
            problems.append(
                "%s: version %s != applies_to %s"
                % (relative, version, applies_to))
        if version:
            pairs.add(version)
        if applies_to:
            pairs.add(applies_to)
        if version and version != expected:
            problems.append(
                "%s: version %s != software %s"
                % (relative, version, expected))
        if applies_to and applies_to != expected:
            problems.append(
                "%s: applies_to %s != software %s"
                % (relative, applies_to, expected))

    if len(pairs) > 1:
        problems.append("mixed version pair: " + ", ".join(sorted(pairs)))
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_sad_check",
        description="Verify the SAD type and version contract.")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    problems = check(args.root)
    if problems:
        for problem in problems:
            print("sad: " + problem, file=sys.stderr)
        return 1
    expected = read_version(args.root)
    print("sad: OK (%d files, version %s)" % (len(scan(args.root)), expected))
    return 0


if __name__ == "__main__":
    sys.exit(main())
