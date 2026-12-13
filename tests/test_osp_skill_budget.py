"""K104 surface budgets: five sections, line/word limits, references, no duplicate rules."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"

ATOM = {"osp-arm", "osp-board", "osp-status", "osp-why"}
STEPS_ENTRY = {"osp-problem-definition"}
HEADINGS = ("## Trigger", "## Modes", "## Gates", "## Stop", "## References")
# Structural pointers are one shared skeleton, not duplicated rules.
ALLOW = (
    "## ",
    "|",
    "- shared stage, evidence, review, and commit gates:",
    "- shared stage and gate contract:",
    "- the full contract (",
    "- stop at the boundary defined in",
    "- full contract:",
    "- see boundaries in the full contract.",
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


def test_every_entry_has_the_five_sections_in_order():
    for name, text in entries().items():
        headings = list(HEADINGS)
        if name in STEPS_ENTRY:
            headings[1] = "## Steps"
        positions = [text.find(heading) for heading in headings]
        assert all(pos >= 0 for pos in positions), (name, positions)
        assert positions == sorted(positions), name


def test_entry_line_budgets():
    for name, text in entries().items():
        lines = len(text.splitlines())
        limit = 60 if name in ATOM else 120
        assert lines <= limit, f"{name}: {lines} > {limit}"


def test_description_word_budget():
    for name, text in entries().items():
        words = len(description(text).split())
        assert words <= 40, f"{name}: {words} words"


def test_body_reference_exists_and_is_bounded():
    for name in entries():
        ref = SKILLS / name / "references" / f"{name}.md"
        assert ref.is_file(), name
        lines = len(ref.read_text(encoding="utf-8").splitlines())
        assert lines > 0, name
        assert lines <= 300, f"{name}: {lines} reference lines"


def test_only_skill_entries_carry_yaml_front_matter():
    for path in list(SKILLS.glob("*/references/**/*.md")) + list(
            SKILLS.glob("*/routes/**/*.md")):
        first = path.read_text(encoding="utf-8").splitlines()[0].strip()
        assert first != "---", path


def test_every_referenced_path_exists():
    for name, text in entries().items():
        for rel in re.findall(r"`((?:\.\./|references/|routes/)[^`]+\.md)`", text):
            assert (SKILLS / name / rel).resolve().is_file(), f"{name}: {rel}"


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
