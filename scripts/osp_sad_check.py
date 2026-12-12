#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:sad-check — verify the living-document contract (SAD and PRD).

Every Markdown file under ``docs/sad/`` must carry ``type: sad`` and one
``version`` / ``applies_to`` pair, and that pair must match the target
repository's version. The version is read from a root ``VERSION`` file first,
then ``scripts/version.py``, then the shipped OSP version. ``docs/prd/index.md``
must carry ``type: prd`` and a ``version``; a phase file named
``<yyyy-mm-dd>-p<n>.md`` carries ``type: prd`` and a ``status`` instead. Both
living indexes carry a ``## Revision history`` section, and no archived
document may still claim ``status: active``. This is a release check, not a
per-commit gate.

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
SAD_INDEX_REL = "docs/sad/index.md"
PRD_REL = Path("docs") / "prd"
PRD_INDEX_REL = "docs/prd/index.md"
ARCHIVE_RELS = ("docs/trd/archive", "docs/prd/archive")
REVISION_HEADING = "## Revision history"
ACTIVE_STATUS_RE = re.compile(r"status\s*:\s*active\b", re.IGNORECASE)
PRD_PHASE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-p\d+\.md$")


def read_version(root):
    """Read the target repo's version: root VERSION, scripts/version.py, shipped."""
    root = Path(root)
    version_file = root / "VERSION"
    if version_file.is_file():
        for line in version_file.read_text(encoding="utf-8").splitlines():
            value = line.strip()
            if value and not value.startswith("#"):
                return value
    path = root / "scripts" / "version.py"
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
    if not any(relative == SAD_INDEX_REL for relative, _ in files):
        problems.append("missing %s" % SAD_INDEX_REL)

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

    problems.extend(check_revision_history(root))
    problems.extend(check_prd(root))
    problems.extend(check_archives(root))
    return problems


def check_revision_history(root):
    """Both living indexes must carry a ``## Revision history`` section."""
    problems = []
    sad_index = root / SAD_INDEX_REL
    if sad_index.is_file() and REVISION_HEADING not in sad_index.read_text(
            encoding="utf-8"):
        problems.append("%s: missing '%s'" % (SAD_INDEX_REL, REVISION_HEADING))
    prd_index = root / PRD_INDEX_REL
    if prd_index.is_file() and REVISION_HEADING not in prd_index.read_text(
            encoding="utf-8"):
        problems.append("%s: missing '%s'" % (PRD_INDEX_REL, REVISION_HEADING))
    return problems


def check_prd(root):
    """The PRD overview needs ``id``/``type``/``version``; a phase file needs a status."""
    prd_dir = root / PRD_REL
    if not prd_dir.is_dir():
        return []
    problems = []
    files = [path for path in sorted(prd_dir.glob("*.md"))
             if path.name != "README.md"]
    if not any(path.name == "index.md" for path in files):
        problems.append("missing %s" % PRD_INDEX_REL)
    for path in files:
        relative = path.relative_to(root).as_posix()
        fields = osp_docs_index.parse_front_matter(
            path.read_text(encoding="utf-8"))
        if fields is None:
            problems.append("%s: missing front-matter" % relative)
            continue
        if not fields.get("id"):
            problems.append("%s: missing id" % relative)
        if fields.get("type") != "prd":
            problems.append(
                "%s: type must be 'prd' (got %r)"
                % (relative, fields.get("type")))
        if path.name == "index.md":
            if not fields.get("version"):
                problems.append("%s: missing version" % relative)
        elif PRD_PHASE_RE.match(path.name):
            if not fields.get("status"):
                problems.append("%s: missing status" % relative)
        elif not (fields.get("version") or fields.get("status")):
            problems.append(
                "%s: missing version or status" % relative)
    return problems


def check_archives(root):
    """No archived document may still claim ``status: active``."""
    problems = []
    for rel in ARCHIVE_RELS:
        archive = root / rel
        if not archive.is_dir():
            continue
        for path in sorted(archive.rglob("*.md")):
            if ACTIVE_STATUS_RE.search(path.read_text(encoding="utf-8")):
                problems.append(
                    "%s: archived doc still has status 'active'"
                    % path.relative_to(root).as_posix())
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
