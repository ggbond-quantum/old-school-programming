"""T-large refactor lane: lane skills, routes, and parent-branch mode."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

LANE_SKILLS = {
    "osp-refactor": "skills/osp-refactor/references/osp-refactor.md",
    "osp-baseline": "skills/osp-integrated-acceptance/references/osp-baseline.md",
    "osp-doc-review": "skills/osp-doc-review/references/osp-doc-review.md",
    "osp-bug-framing": "skills/osp-bug-framing/references/osp-bug-framing.md",
    "osp-propagate": "skills/osp-propagate/references/osp-propagate.md",
    "osp-integrated-acceptance": "skills/osp-integrated-acceptance/references/osp-integrated-acceptance.md",
}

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
        for heading in REQUIRED_SECTIONS:
            assert heading in text, f"{name}: {heading}"


def test_refactor_method_has_two_steps_and_serena():
    text = read("skills/osp-refactor/references/osp-refactor.md")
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
    text = read("skills/osp-integrated-acceptance/references/osp-baseline.md")
    for token in (
        "`record`",
        "`verify`",
        "## Mainline baseline",
        "P0 containment",
    ):
        assert token in text, token


def test_doc_review_contract_checks_sad_and_plain_language():
    text = read("skills/osp-doc-review/references/osp-doc-review.md")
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
    text = read("skills/osp-bug-framing/references/osp-bug-framing.md")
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
    text = read("skills/osp-propagate/references/osp-propagate.md")
    for token in (
        "change-level TRD",
        "SAD views",
        "decision log",
        "docs index",
        "stale-reference sweep",
        "osp_sad_check.py",
    ):
        assert token in text, token


def test_integrated_acceptance_contract_leaves_merge_to_osp_merge():
    text = read("skills/osp-integrated-acceptance/references/osp-integrated-acceptance.md")
    for token in (
        "evidence table",
        "osp-baseline",
        "`verify`",
        "SAD/change-TRD",
        "merge+accept ticket",
        "`osp-merge`",
    ):
        assert token in text, token


def test_feature_route_uses_the_lane_skills_and_per_k_scan():
    text = read("skills/osp-feature/routes/feature-refactor.md")
    for token in (
        "osp-refactor",
        "## Refactor brief",
        "Serena",
        "osp-baseline",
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
    text = read("skills/osp-bug/routes/bug-refactor.md")
    for token in (
        "osp-bug-framing",
        "osp-refactor",
        "## Refactor brief",
        "Serena",
        "osp-baseline",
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
    for rel in ("skills/osp-build/references/osp-build.md", "skills/osp-build/references/osp-implement-spec.md"):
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
        text = read(rel)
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

    for rel in ("skills/osp-feature/references/osp-feature.md", "skills/osp-bug/references/osp-bug.md"):
        text = read(rel)
        for name in LANE_SKILLS:
            if "osp-feature" in rel and name in (
                "osp-bug-framing",
            ):
                continue
            assert name in text, f"{rel}: {name}"

    readme = read("docs/README.md")
    for name in LANE_SKILLS:
        assert name in readme, name

    help_text = read("skills/osp-status/references/osp-help.md")
    assert "**Architecture** [CA]" in help_text
    assert "skills/osp-architecture/SKILL.md" in help_text
