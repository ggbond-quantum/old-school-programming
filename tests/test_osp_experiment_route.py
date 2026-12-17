"""Experiment route: entry, two lanes, triage, protocol, template, and docs."""

from pathlib import Path

from scripts.osp_docs_index import parse_front_matter

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
ROUTES = SKILLS / "osp-experiment" / "routes"


def _read(path):
    return path.read_text(encoding="utf-8")


def _stage_rows(text):
    rows = []
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0].isdigit():
            rows.append(cells)
    return rows


def test_experiment_entry_is_the_full_workflow():
    entry = _read(SKILLS / "osp-experiment" / "SKILL.md")
    text = entry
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
        "## Stage table", "intake", "pm", "worker lead", "instrument",
        "RED", "GREEN", "finding", "reviewer", "commit batch", "cause-found",
        "signature-found", "not-reproduced", "T-medium", "N-run", "touches",
        "writeback", "close", "## Route checklist", "design", "waiver",
    ):
        assert needle in text
    rows = _stage_rows(text)
    assert rows
    assert all(row[5] == "0" for row in rows)


def test_validation_lane_contract():
    text = _read(ROUTES / "experiment-validation.md")
    for needle in (
        "## Stage table", "pm", "worker lead", "algorithm design",
        "algo-designer", "protocol", "freeze", "frozen_at", "known-answer",
        "determinism", "candidate", "Run record", "decision order",
        "adopt", "reject", "iterate", "inconclusive", "protocol_source",
        "commit batch", "client", "exp/K<n>-<slug>", "## Route checklist",
    ):
        assert needle in text
    rows = _stage_rows(text)
    review = [row for row in rows if row[1] == "review"]
    assert review
    assert all("reviewer" in row[2] for row in review)
    measured = [int(row[0]) for row in rows
                if "instrument" in row[1] or "run" in row[1]]
    assert measured
    assert all(int(row[0]) > max(measured) for row in review)
    verdict = [row for row in rows if row[1] == "verdict"]
    assert verdict
    assert all("client" in row[2] for row in verdict)


def test_triage_rubric_and_budget():
    rubric = _read(SKILLS / "osp-triage" / "triage.md")
    for needle in (
        "## Experiment rubric", "Verdict impact", "Instrument complexity",
        "Run cost/duration", "Data sensitivity/volume", "Reproducibility",
        "experiment-diagnostic.md", "experiment-validation.md", "size_history",
    ):
        assert needle in rubric
    triage = _read(SKILLS / "osp-triage" / "SKILL.md")
    assert "experiment (standalone)" in triage
    assert "protocol_source" in triage
    assert "T-medium" in triage


def test_protocol_experiment_contracts():
    doc_system = _read(SKILLS / "osp-workflow" / "doc-system.md")
    review = _read(SKILLS / "osp-workflow" / "review.md")
    experiment = _read(SKILLS / "osp-experiment" / "SKILL.md")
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
    feature = _read(SKILLS / "osp-feature" / "SKILL.md")
    assert "Feature spike" in feature and "osp-experiment" in feature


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
    help_text = _read(SKILLS / "osp-status" / "references" / "help.md")
    assert "**Experiment** [EX]" in help_text
    assert "diagnose" in help_text
    assert "validation" in help_text
