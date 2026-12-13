"""osp-help: the static beginner guide for four workflows and two reviews."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HELP = REPO / "skills" / "osp-status" / "references" / "osp-help.md"

WORKFLOWS = ("Feature", "Bug", "Experiment", "MVP")
REVIEWS = ("Architecture", "Algorithm")
MENU_CODES = ("[FT]", "[BG]", "[EX]", "[MV]", "[CA]", "[AL]")
COLUMNS = (
    "Workflow (menu code)",
    "Use it when",
    "Don't use it when",
    "First step",
    "What you decide",
)
SKILL_PATHS = (
    "skills/osp-feature/SKILL.md",
    "skills/osp-bug/SKILL.md",
    "skills/osp-experiment/SKILL.md",
    "skills/osp-mvp/SKILL.md",
    "skills/osp-architecture/SKILL.md",
    "skills/osp-algorithm/SKILL.md",
)


def read_help():
    return HELP.read_text(encoding="utf-8")


def test_help_is_a_static_four_workflow_and_two_review_guide():
    text = read_help()
    assert text.startswith("---")
    assert "name: osp-help" in text
    assert "explicitly asks" in text
    assert "does not read project state" in text
    assert "four user-facing workflows" in text
    assert "two teaching reviews" in text
    for name in WORKFLOWS + REVIEWS:
        assert f"**{name}**" in text, name
    for code in MENU_CODES:
        assert code in text, code
    rows = [line for line in text.splitlines() if line.startswith("| **")]
    assert len(rows) == 6
    for column in COLUMNS:
        assert column in text, column


def test_help_starts_every_workflow_with_triage_and_points_to_the_boundaries():
    text = read_help()
    assert text.count("/osp-triage") >= 4
    assert "/osp-status" in text
    assert "/osp-why" in text
    assert "/osp-init" in text
    assert "osp-workflow" in text
    assert "not a separate choice" in text
    assert "Answer in the user's language" in text
    assert "docs/sad/06_runtime_view.md" in text
    for path in SKILL_PATHS:
        assert path in text, path


def test_help_is_short_and_has_no_role_or_skill_catalog():
    text = read_help()
    assert len(text.splitlines()) <= 100
    for forbidden in ("Role map", "Skill map", "Intent routing", "Completion detection"):
        assert forbidden not in text, forbidden
    assert "roles/" not in text
    assert "b-analyst" not in text
    assert "r-analyst" not in text
