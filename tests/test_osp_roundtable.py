"""Roundtable triggers, evidence discipline, and meeting minutes: contract, skill, template, tooling."""

import re
import tempfile
from pathlib import Path

from scripts.osp_docs_index import DOC_DIRS, parse_front_matter, scan_docs
from scripts import osp_watchdog

REPO = Path(__file__).resolve().parents[1]


def _read(*parts):
    return (REPO.joinpath(*parts)).read_text(encoding="utf-8")


def test_roundtable_contract_exists_with_trigger_table_and_suggestion_tier():
    text = _read("skills", "osp-workflow", "roundtable.md")
    assert "## Trigger scenarios" in text
    # Exactly three scenarios: numbered rows 1..3 and no row 4.
    rows = re.findall(r"^\| (\d+) \|", text, flags=re.M)
    assert rows == ["1", "2", "3"]
    for scenario in ("Requirement or scope conflict", "T-large option comparison",
                     "One-way-door stress test"):
        assert scenario in text
    assert "osp-feature" in text
    assert "osp-architecture" in text
    assert "osp-algorithm" in text
    # Suggestion tier: must propose, the user decides; never a gate or ticket.
    assert "must propose" in text
    assert "the user decides" in text
    assert "never a gate" in text.lower() or "never gates" in text.lower()
    assert "attention ticket" in text
    # Exclusions and handoff-only write-back.
    assert "Experiment child" in text
    assert "never writes" in text and "ADR" in text


def test_roundtable_contract_references_neighbors_without_restating_them():
    text = _read("skills", "osp-workflow", "roundtable.md")
    assert "osp-party-mode" in text
    assert "teaching.md" in text
    assert "templates/process/minutes.md" in text


def test_party_mode_keeps_name_and_gains_effectiveness_mechanisms():
    entry = _read("skills", "osp-party-mode", "SKILL.md")
    text = entry + "\n" + _read(
        "skills", "osp-party-mode", "references", "osp-party-mode.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-party-mode"
    # Open-ended session rule is preserved verbatim.
    assert "keep going until the user signals done" in text
    # Never write unasked is preserved.
    assert "never write unasked" in text.lower() or "Never write unasked" in text
    # Consensus-too-fast detection with a devil's advocate.
    assert "devil" in text.lower()
    assert "consensus" in text.lower()
    # Independent mode is suggested for the one-way-door stress test.
    assert "independent" in text.lower()
    assert "one-way-door" in text
    # Evidence discipline is owned by the roundtable contract; this skill points
    # there and keeps only the moderator's enforcement duty.
    assert "../osp-workflow/roundtable.md" in text
    assert "Evidence discipline" in text
    assert "every key claim carries" not in text
    assert "only evidence-backed decisions enter the closing table" not in text
    owner = _read("skills", "osp-workflow", "roundtable.md")
    assert "opinion" in owner.lower()
    assert "unresolved" in owner.lower()
    # Minutes are offered at close; the handoff path is stated.
    assert "minutes" in text.lower()
    assert "handoff" in text.lower()


def test_minutes_template_has_front_matter_and_six_sections():
    text = _read("templates", "process", "minutes.md")
    fields = parse_front_matter(text)
    assert fields["type"] == "minutes"
    assert fields["date"] == "<yyyy-mm-dd>"
    assert "work_item" in text
    for section in ("## Topic", "## Cast", "## Main conflicts", "## Conclusions",
                    "## Unresolved", "## Next action"):
        assert section in text
    assert "evidence" in text.lower()


def test_docs_index_and_watchdog_accept_minutes_under_docs_meetings():
    assert "meetings" in DOC_DIRS
    assert "meetings" in osp_watchdog.DOC_DIRS
    # End-to-end: a well-formed minutes file in a temp root is indexed and
    # passes the watchdog front-matter check.
    minutes_text = (
        "---\nid: minutes-2026-12-05-test\ntype: minutes\nwork_item: K63\n"
        "status: draft\nsupersedes: null\nowner: architect\ncreated: 2026-12-05\n"
        "---\n\n# Minutes: test\n"
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        (tmp / "docs" / "meetings").mkdir(parents=True)
        (tmp / "docs" / "meetings" / "2026-12-05-test.md").write_text(
            minutes_text, encoding="utf-8"
        )
        entries = scan_docs(tmp)
        assert len(entries) == 1
        assert entries[0]["type"] == "minutes"
        assert entries[0]["doc_id"] == "minutes-2026-12-05-test"
        assert entries[0]["work_item"] == "K63"
        verdict = osp_watchdog.check_front_matter(tmp)
        assert verdict["name"] == "front_matter"
        assert verdict["status"] == "ok"


def test_routes_reference_the_roundtable_contract_at_trigger_points():
    feature_agile = _read("skills", "osp-feature", "routes", "feature-agile.md")
    feature_arch = _read("skills", "osp-feature", "routes", "feature-architecture.md")
    for text in (feature_agile, feature_arch):
        assert "../osp-workflow/roundtable.md" in text
        assert "roundtable" in text.lower()
    arch = _read("skills", "osp-architecture", "references", "osp-architecture.md")
    assert "../osp-workflow/roundtable.md" in arch
    # The reference sits with the one-way-door material, not in isolation.
    assert "One-way door" in arch
    algo = _read("skills", "osp-algorithm", "references", "osp-algorithm.md")
    assert "../osp-workflow/roundtable.md" in algo
    assert "Metric gate" in algo
