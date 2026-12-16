"""K105: osp-why term lookup mode and the glossary-delta protocol."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WHY = REPO / "skills" / "osp-why"
TERM = WHY / "references" / "term-lookup.md"


def read(path):
    return path.read_text(encoding="utf-8")


def test_entry_names_term_lookup_and_the_mode():
    entry = read(WHY / "SKILL.md")
    description = ""
    for line in entry.splitlines():
        if line.startswith("description:"):
            description = line[len("description:"):].strip().lower()
            break
    assert "term" in description
    assert "docs/context.md" in description
    assert "term lookup" in entry.lower()
    assert "glossary delta" in entry.lower()
    assert "| term | `references/term-lookup.md` |" in entry


def test_term_reference_uses_the_glossary_and_proposes_a_delta():
    text = read(TERM)
    for token in (
        "Term lookup",
        "docs/CONTEXT.md",
        "Glossary",
        "Avoid",
        "glossary delta",
        "explicit approval",
    ):
        assert token in text, token


def test_term_lookup_is_explain_only_and_handles_ambiguity():
    text = " ".join(read(TERM).split()).lower()
    assert "ambiguous" in text
    assert "never edits" in text
    assert "never modifies files" in text
    assert "never regenerates code" in text
    assert "never opens or moves a ticket" in text


def test_teaching_contract_links_term_lookup_to_osp_why():
    text = read(REPO / "skills" / "osp-workflow" / "teaching.md")
    assert "term" in text and "osp-why" in text
    assert "glossary delta" in text


def test_missing_terms_triage_general_vs_project():
    text = " ".join(read(TERM).split()).lower()
    assert "industry-general" in text
    assert "project-specific" in text
    assert "general knowledge" in text
    assert "do not propose a glossary delta" in text
    entry = read(WHY / "SKILL.md").lower()
    assert "only for project terms" in entry
    teaching = " ".join(read(REPO / "skills" / "osp-workflow" / "teaching.md").split()).lower()
    assert "term-lookup triage" in teaching


def test_term_reference_is_within_the_reference_budget():
    assert TERM.is_file()
    assert len(read(TERM).splitlines()) <= 300
