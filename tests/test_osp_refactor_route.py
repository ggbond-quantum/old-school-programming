"""Refactor method: no work type, no routes, used by the T-large lanes."""

from pathlib import Path

from scripts.osp_docs_index import parse_front_matter

REPO = Path(__file__).resolve().parents[1]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def test_refactor_is_a_method_not_a_work_type():
    entry = read("skills/osp-refactor/SKILL.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-refactor"
    assert "Not a work type" in fields["description"]
    assert not (REPO / "skills" / "osp-refactor" / "routes").exists()


def test_refactor_method_keeps_the_behavior_baseline_and_batch_contract():
    text = read("skills/osp-refactor/SKILL.md")
    for token in (
        "Behavior baseline",
        "expand",
        "migrate",
        "contract",
        "refactor",
        "lens",
        "final",
        "batch",
    ):
        assert token in text, token
    for lane in (
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-refactor.md",
    ):
        assert (REPO / lane).is_file(), lane
        assert "osp-refactor" in read(lane), lane


def test_triage_has_no_refactor_type_or_lane():
    triage = read("skills/osp-triage/SKILL.md")
    assert "| refactor |" not in triage
    assert "osp-refactor" not in triage
    rubric = read("skills/osp-triage/triage.md")
    assert "## Refactor rubric" not in rubric
    assert "refactor-agile.md" not in rubric
    assert "refactor-architecture.md" not in rubric
