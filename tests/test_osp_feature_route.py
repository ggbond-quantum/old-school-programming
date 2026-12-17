"""T-medium Feature route: one document-convergence stage before implement."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def stage_rows(section):
    rows = []
    for line in section.splitlines():
        if re.match(r"^\| \d+ \|", line.strip()):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def test_t_medium_has_a_single_document_convergence_stage():
    text = read("skills/osp-feature/routes/feature-agile.md")
    section = text.split("## T-medium", 1)[1].split("\n## ", 1)[0]
    rows = stage_rows(section)
    stages = [row[1].lower() for row in rows]
    convergence = [i for i, s in enumerate(stages) if "document convergence" in s]
    assert len(convergence) == 1, stages
    idx = convergence[0]
    # Design deltas and convergence share one stage between framing and implement.
    assert "design deltas" in stages[idx], stages
    framing = next(i for i, s in enumerate(stages) if "problem definition" in s)
    implement = next(i for i, s in enumerate(stages) if s == "implement")
    assert framing < idx < implement, stages
    assert "framing baseline" in rows[framing][3].lower()
    assert "downstream deltas" in rows[idx][3].lower()


def test_ui_bearing_feature_uses_problem_definition_and_spec_section():
    assert (REPO / "skills/osp-problem-definition/references/ui-design.md").is_file()
    assert not (REPO / "skills/osp-ui-design").exists()
    spec_template = read("templates/spec/spec.md")
    assert "## UI design" in spec_template
    for rel in (
        "skills/osp-feature/SKILL.md",
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-problem-definition/SKILL.md",
        "skills/osp-spec/SKILL.md",
    ):
        assert "## UI design" in read(rel), rel
