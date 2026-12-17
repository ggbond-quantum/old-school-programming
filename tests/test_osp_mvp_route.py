"""MVP workflow: sixth type, one greenfield route, four gates, and modes."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def flat(rel):
    return " ".join(read(rel).split())


def frontmatter(text):
    lines = text.splitlines()
    assert lines[0].strip() == "---"
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip("'")
    return fields


def test_mvp_entry_is_a_full_workflow():
    entry = read("skills/osp-mvp/SKILL.md")
    text = entry
    fields = frontmatter(entry)
    assert fields["name"] == "osp-mvp"
    assert "Not for" in fields["description"]
    body = " ".join(text.split())
    for token in (
        "routes/mvp-greenfield.md",
        "Entry boundary",
        "Living PRD",
        "Living SAD",
        "change TRD",
        "Parent and child Specs",
        "VERSION",
    ):
        assert token in body, token


def test_mvp_route_has_twelve_stages_and_four_gates():
    text = read("skills/osp-mvp/routes/mvp-greenfield.md")
    stages = re.findall(r"^\| \d+ \|", text, re.MULTILINE)
    assert len(stages) == 12
    body = " ".join(text.split())
    for token in (
        "problem definition",
        "MVP scope",
        "greenfield recon",
        "architecture cold-start",
        "algorithm design (conditional)",
        "design review",
        "architecture decision",
        "decomposition",
        "child delivery",
        "propagation",
        "integrated acceptance",
        "writeback and close",
        "G1",
        "G2",
        "G3",
        "G4",
        "total 4",
        "mvp/K<n>-<slug>",
    ):
        assert token in body, token


def test_mvp_route_documents_and_version():
    body = flat("skills/osp-mvp/routes/mvp-greenfield.md")
    for token in (
        "docs/prd/",
        "docs/sad/",
        "docs/trd/",
        "docs/adr/",
        "docs/specs/",
        "docs/CONTEXT.md",
        "root `VERSION`",
        "0.1.0",
    ):
        assert token in body, token


def test_mvp_route_modes_are_documented():
    assert "greenfield recon" in flat("skills/osp-mvp/routes/mvp-greenfield.md")
    assert "Blank-slate mode (MVP)" in flat("skills/osp-codebase-design/SKILL.md")
    assert "Cold-start mode (missing SAD)" in flat("skills/osp-architecture-design/SKILL.md")
    acceptance = flat("skills/osp-integrated-acceptance/SKILL.md")
    assert "MVP mode" in acceptance


def test_triage_has_the_mvp_type_and_entry_checks():
    body = flat("skills/osp-triage/SKILL.md")
    for token in (
        "| mvp | delivery |",
        "| mvp | `osp-mvp` |",
        "accepted product SAD",
    ):
        assert token in body, token
    rubric = flat("skills/osp-triage/triage.md")
    for token in (
        "MVP entry checklist",
        "no runnable product code",
        "accepted product SAD",
    ):
        assert token in rubric, token


def test_mvp_is_in_the_pm_skills():
    role = read("roles/pm/SOUL.md")
    assert "| MV |" in role
    assert "`osp-mvp`" in role


def test_help_and_sad_record_four_workflows():
    help_text = flat("skills/osp-status/references/help.md")
    assert "[MV]" in help_text
    assert "skills/osp-mvp/SKILL.md" in help_text

    sad_01 = flat("docs/sad/01_introduction_and_goals.md")
    assert "| MVP |" in sad_01
    sad_06 = flat("docs/sad/06_runtime_view.md")
    assert "| MVP |" in sad_06
    sad_09 = flat("docs/sad/09_architecture_decisions.md")
    assert "2026-12-06-mvp-as-seventh-workflow" in sad_09
