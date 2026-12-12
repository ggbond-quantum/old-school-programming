"""T-large architecture lane: seven skill contracts, routes, and parent-branch mode."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

LANE_SKILLS = {
    "osp-architecture-scan": "skills/osp-architecture/references/osp-architecture-scan.md",
    "osp-baseline": "skills/osp-integrated-acceptance/references/osp-baseline.md",
    "osp-doc-review": "skills/osp-doc-review/references/osp-doc-review.md",
    "osp-bug-framing": "skills/osp-bug/references/osp-bug-framing.md",
    "osp-decompose": "skills/osp-decompose/references/osp-decompose.md",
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
        text = read(rel)
        assert "## Handoff" not in text, name
        assert "## Stage handoff" not in text, name
        for heading in REQUIRED_SECTIONS:
            assert heading in text, f"{name}: {heading}"


def test_scan_contract_has_two_modes_and_a_receipt():
    text = read("skills/osp-architecture/references/osp-architecture-scan.md")
    for token in (
        "`full`",
        "`impact`",
        ".osp/context/scans/K<n>-architecture-scan.md",
        ".osp/context/scans/K<n>-impact.md",
        "## Receipt",
        "subagent",
        "file:line",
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
        "change-level TRD",
        "## Document review",
        "plain-language summary",
        "latest accepted",
        "latest decision wins",
    ):
        assert token in text, token


def test_bug_framing_contract_has_six_items_and_parent_spec():
    text = read("skills/osp-bug/references/osp-bug-framing.md")
    for token in (
        "six framing items",
        "expectation source",
        "parent Bug Spec",
        "osp-problem-definition",
    ):
        assert token in text, token


def test_decompose_contract_enforces_child_cap_and_traces():
    text = read("skills/osp-decompose/references/osp-decompose.md")
    for token in (
        "T-small",
        "T-medium",
        "parent: K<n>",
        "`covers`",
        "`verify`",
        "pure refactor",
        "one parent branch",
    ):
        assert token in text, token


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
    text = read("skills/osp-feature/routes/feature-architecture.md")
    for token in (
        "osp-architecture-scan",
        ".osp/context/scans/K<n>-architecture-scan.md",
        "osp-doc-review",
        "osp-decompose",
        "osp-propagate",
        "osp-integrated-acceptance",
        "plain-language summary",
        "change-level TRD",
    ):
        assert token in text, token
    assert "TopoCodology" not in text


def test_bug_route_uses_the_lane_skills_and_baseline():
    text = read("skills/osp-bug/routes/bug-architecture.md")
    for token in (
        "osp-bug-framing",
        "osp-architecture-scan",
        ".osp/context/scans/K<n>-impact.md",
        ".osp/context/scans/K<n>-architecture-scan.md",
        "osp-baseline",
        "## Mainline baseline",
        "osp-doc-review",
        "osp-decompose",
        "osp-propagate",
        "osp-integrated-acceptance",
        "P0 containment",
    ):
        assert token in text, token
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
    protocol = read("skills/osp-workflow/protocol.md")
    for token in (
        "## T-large architecture lane gates",
        "osp-architecture-scan",
        "osp-doc-review",
        "osp-decompose",
        "osp-propagate",
        "osp-integrated-acceptance",
        "Parent-branch mode",
        "osp_sad_check.py",
    ):
        assert token in protocol, token

    for rel in ("skills/osp-feature/references/osp-feature.md", "skills/osp-bug/references/osp-bug.md"):
        text = read(rel)
        for name in LANE_SKILLS:
            if "osp-feature" in rel and name in (
                "osp-bug-framing",
                "osp-baseline",
            ):
                continue
            assert name in text, f"{rel}: {name}"

    readme = read("docs/README.md")
    for name in LANE_SKILLS:
        assert name in readme, name

    help_text = read("skills/osp-status/references/osp-help.md")
    assert "**Architecture** [AR]" in help_text
    assert "skills/osp-architecture/SKILL.md" in help_text
