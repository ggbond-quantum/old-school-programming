"""T-medium Feature route: document convergence and the stage handoff budget."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def flat(rel):
    return " ".join(read(rel).split())


def test_t_medium_has_a_single_document_convergence_stage():
    t_medium = " ".join(
        read("skills/osp-feature/routes/feature-agile.md")
        .split("## T-medium", 1)[1]
        .split()
    ).lower()
    for token in (
        "design deltas",
        "document convergence",
        "downstream deltas",
        "framing baseline",
    ):
        assert token in t_medium, token
    # The convergence stage sits after the design deltas and before implement.
    assert t_medium.index("design deltas") < t_medium.index(
        "document convergence"
    )
    assert t_medium.index("document convergence") < t_medium.index("implement")


def test_protocol_has_the_stage_handoff_budget():
    protocol = flat("skills/osp-workflow/protocol.md")
    assert "## Stage convergence and handoff budget" in protocol


def test_problem_definition_marks_the_t_medium_baseline():
    text = flat("skills/osp-problem-definition/SKILL.md")
    assert "framing baseline" in text
    assert "convergence" in text


def test_worker_lead_points_at_the_handoff_budget_owner():
    # The lead-role assignment table and the handoff budget share one owner.
    text = flat("skills/osp-workflow/protocol.md")
    assert "## Lead roles (assignment)" in text
    assert "## Stage convergence and handoff budget" in text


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
