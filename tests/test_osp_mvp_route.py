"""MVP workflow: seventh type, one greenfield route, four gates, and modes."""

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
    text = entry + "\n" + read("skills/osp-mvp/references/osp-mvp.md")
    fields = frontmatter(entry)
    assert fields["name"] == "osp-mvp"
    assert "Not for" in fields["description"]
    body = " ".join(text.split())
    for token in (
        "routes/mvp-greenfield.md",
        "Entry boundary",
        "no runnable product code",
        "no accepted product SAD",
        "Always T-large",
        "Four client touches",
        "Living PRD",
        "Living SAD",
        "change TRD",
        "Parent and child Specs",
        "VERSION",
    ):
        assert token in body, token


def test_mvp_route_has_sixteen_stages_and_four_gates():
    text = read("skills/osp-mvp/routes/mvp-greenfield.md")
    stages = re.findall(r"^\| \d+ \|", text, re.MULTILINE)
    assert len(stages) == 16
    body = " ".join(text.split())
    for token in (
        "problem definition",
        "MVP scope",
        "greenfield recon",
        "architecture bootstrap",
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
        "known / assumed / unknown",
        "views/data-and-state.md",
    ):
        assert token in body, token


def test_mvp_route_modes_are_documented():
    assert "greenfield" in flat("skills/osp-architecture/references/osp-architecture-scan.md")
    assert "product_code: none" in flat("skills/osp-architecture/references/osp-architecture-scan.md")
    assert "Blank-slate mode (MVP)" in flat("skills/osp-codebase-design/references/osp-codebase-design.md")
    assert "Bootstrap mode (MVP)" in flat("skills/osp-architecture/references/osp-architecture-design.md")
    acceptance = flat("skills/osp-integrated-acceptance/references/osp-integrated-acceptance.md")
    assert "MVP mode" in acceptance
    assert "clean environment" in acceptance


def test_mvp_decomposition_limits_and_foundation():
    body = flat("skills/osp-decompose/references/osp-decompose.md")
    for token in (
        "MVP parent (greenfield)",
        "Exactly one foundation child",
        "Two to five vertical-slice children",
        "six children in total",
        "root `VERSION` file",
        "passing smoke test",
        "README quickstart",
    ):
        assert token in body, token


def test_mvp_done_definition():
    body = flat("skills/osp-mvp/routes/mvp-greenfield.md")
    for token in (
        "walking skeleton runs",
        "real entry point",
        "All tests pass",
        "clean environment",
        "SAD and PRD agree",
        "No Blocker or High",
        "client personally runs the demo",
    ):
        assert token in body, token


def test_triage_has_the_mvp_type_and_entry_checks():
    body = flat("skills/osp-triage/references/osp-triage.md")
    for token in (
        "one of seven",
        "| mvp | delivery |",
        "| mvp | `osp-mvp` |",
        "grill ≤10 rounds",
        "accepted product SAD",
    ):
        assert token in body, token
    rubric = flat("skills/osp-triage/triage.md")
    for token in (
        "MVP entry checklist",
        "no runnable product code",
        "accepted product SAD",
        "never re-grades below T-large",
    ):
        assert token in rubric, token


def test_mvp_is_in_the_am_menu():
    role = read("roles/am/role.toml")
    assert 'code = "MV"' in role
    assert 'skill = "osp-mvp"' in role


def test_help_and_sad_record_seven_workflows():
    help_text = flat("skills/osp-status/references/osp-help.md")
    assert "seven user-facing workflows" in help_text
    assert "[MV]" in help_text
    assert "skills/osp-mvp/SKILL.md" in help_text
    assert "Never invent a workflow or a menu code outside this list." in help_text

    sad_01 = flat("docs/sad/01_introduction_and_goals.md")
    assert "seven work types" in sad_01
    assert "| MVP |" in sad_01
    sad_06 = flat("docs/sad/06_runtime_view.md")
    assert "Seven lifecycles" in sad_06
    assert "| MVP |" in sad_06
    sad_09 = flat("docs/sad/09_architecture_decisions.md")
    assert "2026-12-06-mvp-as-seventh-workflow" in sad_09
