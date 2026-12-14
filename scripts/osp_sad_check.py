#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:sad-check — verify the living-document contract (SAD and PRD).

Every Markdown file under ``docs/sad/`` must carry ``type: sad`` and one
``version`` / ``applies_to`` pair, and that pair must match the target
repository's version when the repository declares one (a root ``VERSION`` file
or ``scripts/version.py``). A project without either file has no version to
compare against, so the pair is only checked for internal consistency.
``docs/prd/index.md`` must carry ``type: prd`` and a ``version``; a phase file
named ``<yyyy-mm-dd>-p<n>.md`` carries ``type: prd`` and a ``status`` instead.
Both living indexes carry a ``## Revision history`` section, and no archived
document may still claim ``status: active``. A repository without ``docs/sad/``
or without OSP-style PRD documents is not applicable and passes.

This is a release check, not a per-commit gate.

Usage:
  python scripts/osp_sad_check.py [--root <repo>]
"""

import argparse
import re
import sys
from pathlib import Path

try:
    from scripts import osp_docs_index
except ImportError:  # direct execution: python scripts/osp_sad_check.py
    import osp_docs_index

SAD_REL = Path("docs") / "sad"
SAD_INDEX_REL = "docs/sad/index.md"
PRD_REL = Path("docs") / "prd"
PRD_INDEX_REL = "docs/prd/index.md"
ARCHIVE_RELS = ("docs/trd/archive", "docs/prd/archive")
REVISION_HEADING = "## Revision history"
ACTIVE_STATUS_RE = re.compile(r"status\s*:\s*active\b", re.IGNORECASE)
PRD_PHASE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-p\d+\.md$")


def read_version(root):
    """Read the target repo's version; None when the repo declares none."""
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
    return None


def scan(root):
    """Return ``(relative_path, text)`` for every SAD document."""
    root = Path(root).resolve()
    directory = root / SAD_REL
    if not directory.is_dir():
        return []
    return [
        (path.relative_to(root).as_posix(),
         path.read_text(encoding="utf-8", errors="replace"))
        for path in sorted(directory.rglob("*.md"))
        if path.name != "README.md"
    ]


def check(root, expected=None):
    """Return contract problems; an empty list means valid or not applicable."""
    root = Path(root).resolve()
    if expected is None:
        expected = read_version(root)
    problems = []
    files = scan(root)
    directory = root / SAD_REL
    if directory.is_dir() and files:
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
            if version and expected and version != expected:
                problems.append(
                    "%s: version %s != software %s"
                    % (relative, version, expected))
            if applies_to and expected and applies_to != expected:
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
            encoding="utf-8", errors="replace"):
        problems.append("%s: missing '%s'" % (SAD_INDEX_REL, REVISION_HEADING))
    prd_index = root / PRD_INDEX_REL
    if prd_index.is_file() and REVISION_HEADING not in prd_index.read_text(
            encoding="utf-8", errors="replace"):
        problems.append("%s: missing '%s'" % (PRD_INDEX_REL, REVISION_HEADING))
    return problems


def _claims_osp_prd(path, fields):
    """Whether a PRD file opts into the OSP PRD contract."""
    if not isinstance(fields, dict):
        return False
    if fields.get("type") == "prd":
        return True
    if str(fields.get("id") or "").startswith("prd"):
        return True
    return bool(PRD_PHASE_RE.match(path.name))


def check_prd(root):
    """The PRD overview needs ``id``/``type``/``version``; a phase file needs a status."""
    prd_dir = root / PRD_REL
    if not prd_dir.is_dir():
        return []
    files = [path for path in sorted(prd_dir.glob("*.md"))
             if path.name != "README.md"]
    if not files:
        return []
    parsed = {
        path: osp_docs_index.parse_front_matter(
            path.read_text(encoding="utf-8", errors="replace"))
        for path in files
    }
    if not any(_claims_osp_prd(path, parsed[path]) for path in files):
        # A docs/prd/ directory with unrelated documents is not our contract.
        return []
    problems = []
    if not any(path.name == "index.md" for path in files):
        problems.append("missing %s" % PRD_INDEX_REL)
    for path in files:
        relative = path.relative_to(root).as_posix()
        fields = parsed[path]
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
            if ACTIVE_STATUS_RE.search(
                    path.read_text(encoding="utf-8", errors="replace")):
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
    files = scan(args.root)
    if not files:
        print("sad: not applicable (no docs/sad)")
        return 0
    expected = read_version(args.root)
    suffix = ", version %s" % expected if expected else ""
    print("sad: OK (%d files%s)" % (len(files), suffix))
    return 0


if __name__ == "__main__":
    sys.exit(main())
