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
        "one pass per document",
    ):
        assert token in t_medium, token
    # The convergence stage sits after the design deltas and before implement.
    assert t_medium.index("design deltas") < t_medium.index(
        "document convergence"
    )
    assert t_medium.index("document convergence") < t_medium.index("implement")


def test_protocol_has_the_stage_handoff_budget():
    dispatch = flat("skills/osp-workflow/dispatch.md")
    for token in (
        "Stage convergence and handoff budget",
        "at most twice per stage",
        "one initial dispatch and one batched revision",
        "third dispatch requires a named new decision or a client ticket",
        "separate budgets",
    ):
        assert token in dispatch, token


def test_problem_definition_marks_the_t_medium_baseline():
    text = flat("skills/osp-problem-definition/SKILL.md")
    assert "framing baseline" in text
    assert "convergence" in text


def test_worker_lead_points_at_the_handoff_budget_owner():
    # K138: the full budget lives in dispatch.md (asserted above); the
    # worker-lead duties reference it by name, not a second copy.
    text = flat("skills/osp-workflow/dispatch.md")
    assert "Worker-lead duties" in text
    assert "Stage convergence and handoff budget" in text
