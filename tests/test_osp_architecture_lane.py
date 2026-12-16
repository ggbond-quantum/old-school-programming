"""T-large refactor lane: lane skills, routes, and parent-branch mode."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

LANE_SKILLS = {
    "osp-refactor": "skills/osp-refactor/SKILL.md",
    "osp-doc-review": "skills/osp-doc-review/SKILL.md",
    "osp-bug-framing": "skills/osp-bug-framing/SKILL.md",
    "osp-propagate": "skills/osp-propagate/SKILL.md",
    "osp-integrated-acceptance": "skills/osp-integrated-acceptance/SKILL.md",
}

ENTRY_SECTIONS = (
    "## Trigger",
    "## Procedure",
    "## Gates",
    "## Stop",
)

REQUIRED_SECTIONS = (
    "## Purpose",
    "## When / When not",
    "## Inputs",
    "## Procedure",
    "## Outputs",
    "## Gates",
    "## Failure and stop rules",
    "## Done and evidence",
    "## Boundaries",
)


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


def test_lane_skills_have_the_contract_shape():
    for name, rel in LANE_SKILLS.items():
        if name == "osp-refactor":
            continue
        text = read(rel)
        assert "## Handoff" not in text, name
        assert "## Stage handoff" not in text, name
        for heading in ENTRY_SECTIONS:
            assert heading in text, f"{name}: {heading}"
    baseline = read("skills/osp-integrated-acceptance/references/baseline.md")
    for heading in REQUIRED_SECTIONS:
        assert heading in baseline, f"baseline: {heading}"


def test_refactor_method_has_two_steps_and_serena():
    text = read("skills/osp-refactor/SKILL.md")
    for token in (
        "Step 1",
        "Step 2",
        "## Refactor brief",
        "file:line",
        "Serena",
        "file reads + grep",
        "characterization",
        "12 dimensions",
    ):
        assert token in text, token


def test_baseline_contract_has_record_verify_and_p0():
    text = read("skills/osp-integrated-acceptance/references/baseline.md")
    for token in (
        "`record`",
        "`verify`",
        "## Mainline baseline",
        "P0 containment",
    ):
        assert token in text, token


def test_doc_review_contract_checks_sad_and_plain_language():
    text = read("skills/osp-doc-review/SKILL.md")
    for token in (
        "SAD",
        "change TRD",
        "## Document review",
        "plain-language summary",
        "latest accepted",
        "latest decision wins",
    ):
        assert token in text, token


def test_bug_framing_contract_has_six_items_and_parent_spec():
    text = read("skills/osp-bug-framing/SKILL.md")
    for token in (
        "six framing items",
        "expectation source",
        "parent Bug Spec",
        "osp-problem-definition",
    ):
        assert token in text, token


def test_no_decompose_or_scan_skill_remains():
    assert not (REPO / "skills" / "osp-decompose" / "SKILL.md").exists()
    assert not (REPO / "skills" / "osp-architecture-scan" / "SKILL.md").exists()
    protocol = read("skills/osp-workflow/protocol.md")
    assert "osp-decompose" not in protocol
    assert "osp-architecture-scan" not in protocol


def test_propagate_contract_updates_sad_and_docs_index():
    text = read("skills/osp-propagate/SKILL.md")
    for token in (
        "change-level TRD",
        "SAD views",
        "decision log",
        "docs index",
        "stale-reference sweep",
        "osp_sad_check.py",
    ):
        assert token in text, token


def test_integrated_acceptance_contract_leaves_merge_to_the_pr_merge_recipe():
    text = read("skills/osp-integrated-acceptance/SKILL.md")
    for token in (
        "evidence table",
        "baseline mode",
        "`verify`",
        "SAD/change-TRD",
        "merge+accept ticket",
        "merge recipe",
    ):
        assert token in text, token


LANE = "skills/osp-refactor/references/tlarge-lane.md"


def test_feature_route_uses_the_lane_skills_and_per_k_scan():
    text = (
        read("skills/osp-feature/routes/feature-refactor.md")
        + "\n"
        + read(LANE)
    )
    for token in (
        "osp-refactor",
        "## Refactor brief",
        "Serena",
        "baseline mode",
        "osp-doc-review",
        "osp-propagate",
        "osp-integrated-acceptance",
        "plain-language summary",
        "change-level TRD",
        "refactor",
    ):
        assert token in text, token
    assert "osp-decompose" not in text
    assert "TopoCodology" not in text


def test_bug_route_uses_the_lane_skills_and_baseline():
    text = (
        read("skills/osp-bug/routes/bug-refactor.md")
        + "\n"
        + read(LANE)
    )
    for token in (
        "osp-bug-framing",
        "osp-refactor",
        "## Refactor brief",
        "Serena",
        "baseline mode",
        "## Behavior baseline",
        "osp-doc-review",
        "osp-propagate",
        "osp-integrated-acceptance",
        "P0 containment",
    ):
        assert token in text, token
    assert "osp-decompose" not in text
    assert "TopoCodology" not in text


def test_parent_branch_mode_is_in_both_delivery_skills():
    for rel in ("skills/osp-build/SKILL.md", "skills/osp-build/references/implement-spec.md"):
        text = read(rel)
        assert "## Parent-branch mode" in text, rel
        assert "parent: K<n>" in text, rel
        assert "parent branch" in text, rel
        assert "per-child merge" in text, rel
        assert "mvp/K<n>-<slug>" in text, rel


def test_protocol_and_entry_skills_name_the_lane_skills():
    for rel in (
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-refactor.md",
    ):
        text = read(rel) + read(LANE)
        for token in (
            "## T-large refactor lane gates",
            "osp-refactor",
            "osp-doc-review",
            "osp-propagate",
            "osp-integrated-acceptance",
            "osp_sad_check.py",
        ):
            assert token in text, (rel, token)
    git = read("skills/osp-workflow/delivery-git.md")
    assert "Parent-branch mode" in git

    for rel in ("skills/osp-feature/SKILL.md", "skills/osp-bug/SKILL.md"):
        text = read(rel)
        for name in LANE_SKILLS:
            if "osp-feature" in rel and name in (
                "osp-bug-framing",
            ):
                continue
            assert name in text, f"{rel}: {name}"
        assert "baseline mode" in text, rel

    readme = read("docs/README.md")
    for name in LANE_SKILLS:
        assert name in readme, name
    assert "baseline mode" in readme

    help_text = read("skills/osp-status/references/help.md")
    assert "**Architecture** [CA]" in help_text
    assert "skills/osp-architecture/SKILL.md" in help_text
