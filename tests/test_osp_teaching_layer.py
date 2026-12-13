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


def test_osp_architecture_is_a_review_skill():
    entry = _read("skills", "osp-architecture", "SKILL.md")
    skill = entry + "\n" + _read(
        "skills", "osp-architecture", "references", "osp-architecture.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-architecture"
    assert "review" in fields["description"].lower()
    for token in (
        "## Input gate",
        "at least one readable architecture diagram",
        "12 dimensions",
        "Status values",
        "## Output template",
        "Top issues (3-5)",
        "No repository reads",
        "../osp-workflow/teaching.md",
    ):
        assert token in skill, token
    for ref in ("references/rubric.md", "references/diagram-types.md"):
        assert (REPO / "skills" / "osp-architecture" / ref).is_file(), ref
        assert ref in entry, ref
    assert not (REPO / "skills" / "osp-architecture" / "routes").exists()


def test_review_skills_have_no_decision_routes():
    assert not (REPO / "skills" / "osp-architecture" / "routes").exists()
    assert not (REPO / "skills" / "osp-algorithm" / "routes").exists()


def test_osp_algorithm_is_a_review_skill():
    entry = _read("skills", "osp-algorithm", "SKILL.md")
    text = entry + "\n" + _read(
        "skills", "osp-algorithm", "references", "osp-algorithm.md")
    fields = parse_front_matter(entry)
    assert fields["name"] == "osp-algorithm"
    assert "review" in fields["description"].lower()
    for token in (
        "## Input gate",
        "pseudocode",
        "one line stating the problem",
        "10 dimensions",
        "## Correctness and complexity",
        "Time:",
        "## Top issues (3-5)",
        "No execution",
        "No implementation, refactor, or Algorithm Note",
        "../osp-workflow/teaching.md",
    ):
        assert token in text, token
    assert (REPO / "skills" / "osp-algorithm" / "references" / "rubric.md").is_file()
    assert "references/rubric.md" in entry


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
