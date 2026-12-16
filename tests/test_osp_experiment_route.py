"""Experiment route: entry, two lanes, triage, protocol, template, and docs."""

from pathlib import Path

from scripts.osp_docs_index import parse_front_matter

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
ROUTES = SKILLS / "osp-experiment" / "routes"


def _read(path):
    return path.read_text(encoding="utf-8")


def test_experiment_entry_is_the_full_workflow():
    entry = _read(SKILLS / "osp-experiment" / "SKILL.md")
    text = entry + "\n" + _read(
        SKILLS / "osp-experiment" / "references" / "osp-experiment.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-experiment"
    assert "Not for" in fields["description"]
    assert "diagnostic" in text and "validation" in text
    assert "routes/experiment-diagnostic.md" in text
    assert "routes/experiment-validation.md" in text
    assert "basic content" not in text
    assert len(entry.splitlines()) <= 110


def test_diagnostic_lane_contract():
    text = _read(ROUTES / "experiment-diagnostic.md")
    for needle in (
        "## Stage table", "intake", "pm (worker lead)", "instrument RED→GREEN",
        "finding", "reviewer", "commit batch", "cause-found", "signature-found",
        "not-reproduced", "T-medium", "N-run", "0 touches", "writeback/close",
        "## Route checklist", "design waiver",
    ):
        assert needle in text
    assert "no cherry-picked" in text.lower()


def test_validation_lane_contract():
    text = _read(ROUTES / "experiment-validation.md")
    for needle in (
        "## Stage table", "pm worker lead", "algorithm design (conditional)",
        "algo-designer", "protocol + freeze", "frozen_at", "known-answer",
        "determinism", "candidate", "Run record", "decision order",
        "adopt", "reject", "iterate", "inconclusive", "protocol_source",
        "| 9 | review | reviewer", "commit batch", "client (PM presents)",
        "exp/K<n>-<slug>", "## Route checklist",
    ):
        assert needle in text
    assert "no product code" in text.lower()


def test_triage_rubric_and_budget():
    rubric = _read(SKILLS / "osp-triage" / "triage.md")
    for needle in (
        "## Experiment rubric", "Verdict impact", "Instrument complexity",
        "Run cost/duration", "Data sensitivity/volume", "Reproducibility",
        "experiment-diagnostic.md", "experiment-validation.md", "size_history",
    ):
        assert needle in rubric
    triage = _read(SKILLS / "osp-triage" / "references" / "osp-triage.md")
    assert "experiment (standalone)" in triage
    assert "protocol_source" in triage
    assert "T-medium" in triage


def test_protocol_experiment_contracts():
    doc_system = _read(SKILLS / "osp-workflow" / "doc-system.md")
    review = _read(SKILLS / "osp-workflow" / "review.md")
    experiment = _read(SKILLS / "osp-experiment" / "references" / "osp-experiment.md")
    assert "## Document tiers (Experiment)" in doc_system
    assert "## Review matrix (Experiment)" in review
    for needle in (
        "## Parent links", "diagnostic child", "validation child",
        "## Experiment freeze and evidence",
        "frozen_at", "experiments/K<n>-<slug>/", "exp/K<n>-<slug>",
        "Experiment checks",
    ):
        assert needle in experiment, needle
    protocol = _read(SKILLS / "osp-workflow" / "protocol.md")
    assert "Experiment / Architecture / Algorithm" not in protocol


def test_parent_handoff_lines():
    bug = _read(SKILLS / "osp-bug" / "references" / "osp-bug.md")
    assert "capped at T-medium" in bug
    feature = _read(SKILLS / "osp-feature" / "references" / "osp-feature.md")
    assert "Feature spike" in feature and "osp-experiment" in feature
    experiment = _read(SKILLS / "osp-experiment" / "references" / "osp-experiment.md")
    assert "standalone hypothesis" in experiment


def test_route_references_exist():
    for route in ("experiment-diagnostic.md", "experiment-validation.md"):
        text = _read(ROUTES / route)
        for ref in ("../../osp-workflow/protocol.md",
                    "../../osp-triage/triage.md"):
            assert ref in text
            assert (ROUTES / ref).resolve().is_file(), ref


def test_docs_and_help_name_the_two_lanes():
    readme = _read(REPO / "docs" / "README.md")
    assert "diagnostic" in readme and "validation" in readme
    assert "frozen_at" in readme
    assert "experiments/K<n>-<slug>/" in readme
    help_text = _read(SKILLS / "osp-status" / "references" / "osp-help.md")
    assert "**Experiment** [EX]" in help_text
    assert "diagnose" in help_text
    assert "validation" in help_text


def test_no_stale_basic_experiment_wording():
    for path in SKILLS.rglob("*.md"):
        text = _read(path)
        assert "This is basic content" not in text, path
        assert "separate Experiment design session" not in text, path
