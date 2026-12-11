"""Refactor workflow: sixth type, two lanes, behavior baseline, and modes."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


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


def test_refactor_entry_is_a_full_workflow():
    entry = read("skills/osp-refactor/SKILL.md")
    text = entry + "\n" + read("skills/osp-refactor/references/osp-refactor.md")
    fields = frontmatter(entry)
    assert fields["name"] == "osp-refactor"
    assert "Not for" in fields["description"]
    for token in (
        "routes/refactor-agile.md",
        "routes/refactor-architecture.md",
        "T-small",
        "T-medium",
        "T-large",
        "Refactor Spec",
        "behavior contract",
        "osp-baseline",
        "osp-code-review",
        "osp-integrated-acceptance",
        "One parent branch",
        "No child Ks",
    ):
        assert token in text, token
    assert "## Handoff" not in text


def test_refactor_agile_lane_has_behavior_and_batches():
    text = read("skills/osp-refactor/routes/refactor-agile.md")
    for token in (
        "T-small",
        "T-medium",
        "eight-section Spec",
        "behavior baseline",
        "target design",
        "osp-build",
        "osp-implement-spec",
        "refactor lens",
        "merge + accept",
        "Route checklist",
    ):
        assert token in text, token


def test_refactor_architecture_lane_has_the_tlarge_chain():
    text = read("skills/osp-refactor/routes/refactor-architecture.md")
    for token in (
        "T-large",
        "osp-architecture-scan",
        ".osp/context/scans/K<n>-architecture-scan.md",
        "osp-baseline",
        "osp-codebase-design",
        "osp-architecture-design",
        "osp-doc-review",
        "target decision",
        "osp-implement-spec",
        "expand",
        "migrate",
        "contract",
        "osp-propagate",
        "osp-integrated-acceptance",
        "Route checklist",
    ):
        assert token in text, token
    assert "child Ks" in text
    assert "osp-decompose" in text


def test_triage_has_the_refactor_type_and_rubric():
    skill = read("skills/osp-triage/references/osp-triage.md")
    for token in (
        "| refactor | delivery | Refactor Spec | architect + pm |",
        "| refactor | `osp-refactor` |",
        "refactor (T-small)",
        "refactor (T-large)",
        "one of seven",
    ):
        assert token in skill, token

    rubric = read("skills/osp-triage/triage.md")
    for token in (
        "Refactor rubric",
        "Behavior risk",
        "Blast radius",
        "Seam/interface change",
        "Reversibility",
        "Test/characterization gap",
        "refactor-agile.md",
        "refactor-architecture.md",
    ):
        assert token in rubric, token


def test_baseline_has_refactor_mode():
    text = read("skills/osp-integrated-acceptance/references/osp-baseline.md")
    for token in (
        "Refactor mode",
        "## Behavior baseline",
        "`record`",
        "`verify`",
        "characterization tests",
        "red baseline",
    ):
        assert token in text, token


def test_build_and_implement_spec_have_refactor_modes():
    for rel in ("skills/osp-build/references/osp-build.md", "skills/osp-build/references/osp-implement-spec.md"):
        text = read(rel)
        assert "Refactor mode" in text, rel
        assert "behavior baseline" in text.lower(), rel
        assert "structure-only" in text, rel


def test_code_review_has_refactor_lens_and_depth():
    text = read("skills/osp-code-review/references/osp-code-review.md")
    for token in (
        "| Refactor |",
        "`refactor`",
        "behavior baseline",
        "structure goal",
        "rollback",
    ):
        assert token in text, token


def test_integrated_acceptance_has_refactor_mode():
    text = read("skills/osp-integrated-acceptance/references/osp-integrated-acceptance.md")
    for token in (
        "Refactor mode",
        "ticket set",
        "`refactor` verify",
        "structure-goal evidence",
        "no child Ks",
    ):
        assert token in text, token


def test_protocol_has_refactor_contracts():
    text = read("skills/osp-workflow/protocol.md")
    for token in (
        "Document tiers (Refactor)",
        "Review matrix (Refactor)",
        "Refactor lane gates",
        "refactor/K<n>",
        "no pure refactor child",
        "behavior baseline",
    ):
        assert token in text, token


def test_refactor_spec_template_has_eight_sections():
    text = read("templates/spec/refactor-spec.md")
    for heading in (
        "## Goal and non-goals",
        "## Behavior contract",
        "## Current inventory",
        "## Target structure",
        "## Batch plan",
        "## Baseline evidence",
        "## Acceptance criteria",
        "## Review and write-back",
    ):
        assert heading in text, heading


def test_refactor_is_in_the_am_menu_help_and_readme():
    role = read("roles/am/role.toml")
    assert 'code = "RF"' in role
    assert 'skill = "osp-refactor"' in role

    help_text = read("skills/osp-status/references/osp-help.md")
    assert "osp-refactor" in help_text
    assert "[RF]" in help_text

    readme = read("docs/README.md")
    assert "osp-refactor" in readme
    assert "refactor-agile.md" in readme
    assert "refactor-architecture.md" in readme


def test_feature_bug_architecture_boundaries_point_to_refactor():
    for rel in (
        "skills/osp-feature/references/osp-feature.md",
        "skills/osp-bug/references/osp-bug.md",
        "skills/osp-architecture/references/osp-architecture.md",
    ):
        assert "osp-refactor" in read(rel), rel


def test_sad_records_the_type_portfolio_and_decision():
    sad_01 = read("docs/sad/01_introduction_and_goals.md")
    assert "seven work types" in sad_01
    assert "Refactor" in sad_01
    sad_06 = read("docs/sad/06_runtime_view.md")
    assert "Seven lifecycles" in sad_06
    assert "| Refactor |" in sad_06
    sad_09 = read("docs/sad/09_architecture_decisions.md")
    assert "2026-12-05-refactor-as-sixth-workflow" in sad_09
