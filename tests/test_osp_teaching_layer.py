"""Decision-support and teaching layer: shared contract, route briefs, templates."""

from pathlib import Path

from scripts.osp_docs_index import parse_front_matter

REPO = Path(__file__).resolve().parents[1]


def _read(*parts):
    return (REPO.joinpath(*parts)).read_text(encoding="utf-8")


def test_teaching_contract_exists_with_style_and_repitch_rules():
    text = _read("skills", "osp-workflow", "teaching.md")
    assert "ASD-STE" in text
    assert "docs/CONTEXT.md" in text
    assert "150" in text
    assert "## Re-pitch protocol" in text
    assert "Explain-only" in text or "explain-only" in text.lower()
    assert "## Style rules" in text
    assert "## Checkpoint explanations" in text


def test_teaching_contract_has_no_gate_of_its_own():
    text = " ".join(_read("skills", "osp-workflow", "teaching.md").split())
    assert "It contains no gate of its own" in text
    assert "enforcement lives where the brief is required" in text


def test_osp_why_gains_repitch_and_defers_style_to_the_contract():
    entry = _read("skills", "osp-why", "SKILL.md")
    text = entry + "\n" + _read("skills", "osp-why", "references", "osp-why.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-why"
    assert "re-pitch" in fields["description"].lower()
    assert "../osp-workflow/teaching.md" in text
    assert "docs/CONTEXT.md" in text
    assert "never modify files" in text
    # The reason-code vocabulary stays owned by osp-why.
    assert "OSP_EVIDENCE_GATE" in text


def test_osp_architecture_route_has_full_stage_table_and_brief_gate():
    entry = _read("skills", "osp-architecture", "SKILL.md")
    skill = entry + "\n" + _read(
        "skills", "osp-architecture", "references", "osp-architecture.md")
    text = _read("skills", "osp-architecture", "routes", "architecture-decision.md")
    assert "basic content" not in skill.lower()
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-architecture"
    for stage in (
        "| 1 | Intake",
        "| 2 | Framing",
        "| 3 | Full-repo scan",
        "| 4 | Domain model",
        "| 5 | Codebase design",
        "| 6 | Architecture design",
        "| 7 | Review",
        "| 8 | Decision",
        "| 9 | Propagation and write-back",
        "| 10 | Close",
    ):
        assert stage in text
    assert "## Decision-class compression" in skill
    assert "Two-way door" in skill
    assert "One-way door" in skill
    assert "no brief, no ticket" in skill
    assert "## Plain-language summary" in skill
    assert "../osp-workflow/teaching.md" in skill
    assert "../osp-workflow/protocol.md" in skill


def test_decision_routes_have_framing_and_close():
    for rel in (
        "skills/osp-architecture/routes/architecture-decision.md",
        "skills/osp-algorithm/routes/algorithm-decision.md",
    ):
        text = _read(*rel.split("/"))
        assert "## Stage table" in text, rel
        assert "Framing" in text, rel
        assert "Propagation and write-back" in text, rel
        assert "Close" in text, rel


def test_osp_algorithm_route_has_stage_table_and_three_brief_gates():
    entry = _read("skills", "osp-algorithm", "SKILL.md")
    text = entry + "\n" + _read(
        "skills", "osp-algorithm", "references", "osp-algorithm.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-algorithm"
    for gate in ("Metric gate", "Protocol gate", "verdict"):
        assert gate in text
    assert "brief gate" in text
    for piece in ("Plain-language restatement", "Candidate trade-off table",
                  "Self-check questions"):
        assert piece in text
    # Child-experiment, instrument-TDD, and freeze rules are preserved.
    assert "--parent K<algorithm>" in text
    assert "protocol_source: K<algorithm>" in text
    assert "instrument is" in text
    assert "never self-accept" in text.lower()
    assert "../osp-workflow/teaching.md" in text


def test_templates_carry_mandatory_plain_language_summary():
    adr = _read("templates", "adr", "adr.md")
    note = _read("templates", "spec", "algorithm-note.md")
    for text in (adr, note):
        assert "## Plain-language summary (mandatory" in text
        assert "150 words" in text
    assert "one-way-door" in adr
    # The three algorithm gates carry their brief notes.
    assert "candidate table" in note
    assert "pre-registration" in note
    assert "adopt / reject / iterate" in note
