"""Skill surface budgets: entry sections, line/word limits, references, no duplicate rules."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"

ATOM = {"osp-arm", "osp-board", "osp-status", "osp-why"}
# Structural pointers are one shared skeleton, not duplicated rules.
ALLOW = (
    "## ",
    "|",
    "- shared stage, evidence, review, and commit gates:",
    "- shared stage and gate contract:",
    "- full contract:",
    "- teaching and explanation rules:",
    "- document-system contract:",
)


def entries() -> dict[str, str]:
    return {
        path.parent.name: path.read_text(encoding="utf-8")
        for path in sorted(SKILLS.glob("*/SKILL.md"))
    }


def description(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("description:"):
            return line[len("description:"):].strip().strip("'")
    raise AssertionError("no description")


def normalized(sentence: str) -> str:
    sentence = sentence.lower()
    sentence = re.sub(r"[^a-z0-9 ]+", " ", sentence)
    return " ".join(sentence.split())


def test_every_entry_has_the_sections_in_order():
    for name, text in entries().items():
        if name == "serena":
            continue
        headings = [line.strip() for line in text.splitlines() if line.startswith("## ")]
        expected = ["## Trigger", "## Procedure"]
        if "## Recipes" in headings:
            expected.append("## Recipes")
        expected += ["## Gates", "## Stop"]
        assert headings == expected, (name, headings)


def test_entry_line_budgets():
    for name, text in entries().items():
        lines = len(text.splitlines())
        limit = 60 if name in ATOM else 120
        assert lines <= limit, f"{name}: {lines} > {limit}"


def test_description_word_budget():
    for name, text in entries().items():
        words = len(description(text).split())
        assert words <= 40, f"{name}: {words} words"


def test_no_owner_body_reference_files_remain():
    for path in SKILLS.glob("*/references/*.md"):
        assert not path.name.startswith("osp-"), path


def test_no_osp_prefixed_reference_names():
    for path in SKILLS.rglob("*.md"):
        if path.name == "SKILL.md":
            continue
        assert not path.name.startswith("osp-"), path


def test_kept_reference_files_are_bounded():
    for path in SKILLS.glob("*/references/**/*.md"):
        lines = len(path.read_text(encoding="utf-8").splitlines())
        assert 0 < lines <= 300, f"{path}: {lines} lines"


def test_only_skill_entries_carry_yaml_front_matter():
    for path in list(SKILLS.glob("*/references/**/*.md")) + list(
            SKILLS.glob("*/routes/**/*.md")) + list(SKILLS.glob("*/triage.md")):
        first = path.read_text(encoding="utf-8").splitlines()[0].strip()
        assert first != "---", path


def test_every_referenced_path_exists():
    for name, text in entries().items():
        for rel in re.findall(r"`((?:\.\./|references/|routes/)[^`]+\.md)`", text):
            assert (SKILLS / name / rel).resolve().is_file(), f"{name}: {rel}"
        for rel in re.findall(r"`((?:[a-z0-9-]+\.md))`", text):
            candidate = SKILLS / name / rel
            if candidate.exists():
                continue
            assert not rel.startswith("osp-"), f"{name}: {rel}"


def test_no_duplicated_rules_across_entries():
    seen: dict[str, set[str]] = defaultdict(set)
    for name, text in entries().items():
        for raw in re.split(r"(?<=[.!?])\s+|\n+", text):
            line = raw.strip()
            if not line or line.lower().startswith(ALLOW):
                continue
            value = normalized(line)
            if len(value) < 30:
                continue
            seen[value].add(name)
    duplicates = {sentence: names for sentence, names in seen.items() if len(names) > 1}
    assert not duplicates, duplicates
