"""Template and skill-schema fixtures for Phase 4."""

import tomllib
from pathlib import Path

from scripts.osp_docs_index import parse_front_matter

REPO = Path(__file__).resolve().parents[1]


def test_algorithm_note_template_has_front_matter_and_sections():
    text = (REPO / "templates" / "spec" / "algorithm-note.md").read_text(encoding="utf-8")
    fields = parse_front_matter(text)
    assert fields["type"] == "algorithm"
    assert fields["owner"] == "algo-designer"
    assert fields["status"] == "draft"
    for heading in ("## Problem", "## Metric", "## Baseline",
                    "## Candidates", "## Protocol", "## Instrument TDD",
                    "## Results", "## Verdict", "## Propagation", "## Links"):
        assert heading in text


def test_experiment_spec_template_has_front_matter_and_sections():
    text = (REPO / "templates" / "spec" / "experiment-spec.md").read_text(encoding="utf-8")
    fields = parse_front_matter(text)
    assert fields["type"] == "spec"
    assert fields["mode"] == "diagnostic | validation"
    assert fields["frozen_at"] == "none"
    assert fields["protocol_source"] == "none"
    for heading in ("## Question / Hypothesis", "## Mode and parent",
                    "## Variables and controls", "## Data and split",
                    "## Metric and baseline", "## Decision rule",
                    "## Instrument (three layers)",
                    "## Protocol and stopping rule", "## Compute budget",
                    "## Pre-registration (frozen)", "## Run record",
                    "## Results", "## Analysis", "## Verdict / Finding",
                    "## Writeback", "## Links"):
        assert heading in text
    assert "Known-answer" in text
    assert "Determinism" in text
    assert "candidate" in text


def test_osp_algorithm_skill_frontmatter():
    text = (REPO / "skills" / "osp-algorithm" / "SKILL.md").read_text(
        encoding="utf-8")
    fields = parse_front_matter(text)
    assert fields["name"] == "osp-algorithm"
    assert fields["description"]


def test_algo_designer_exposes_the_algorithm_skill_menu():
    data = tomllib.loads(
        (REPO / "roles" / "algo-designer" / "role.toml").read_text(
            encoding="utf-8"))
    assert any(item.get("code") == "AL"
               and item.get("skill") == "osp-algorithm"
               for item in data.get("menu", []))
