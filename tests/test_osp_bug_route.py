"""Bug workflow route: entry, lanes, rubric, protocol, and template contracts."""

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


def test_bug_entry_is_the_full_workflow():
    entry = read("skills/osp-bug/SKILL.md")
    text = entry + "\n" + read("skills/osp-bug/references/osp-bug.md")
    assert "Interface only" not in text
    assert "routes/bug-agile.md" in text
    assert "routes/bug-architecture.md" in text
    assert "severity" in text.lower()
    assert "Experiment child" in text
    assert "Feature child" in text
    assert "../osp-workflow/protocol.md" in text
    assert "../osp-triage/triage.md" in text
    assert "## Handoff" not in text
    assert "## Stage handoff" not in text
    fields = frontmatter(entry)
    assert fields["name"] == "osp-bug"
    assert "Not for" in fields["description"]


def test_bug_agile_lane_has_both_tiers_and_gates():
    text = read("skills/osp-bug/routes/bug-agile.md")
    for token in (
        "T-small",
        "T-medium",
        "RED",
        "GREEN",
        "Root cause",
        "merge+accept",
        "osp-tdd",
        "fix/",
        "Route checklist",
    ):
        assert token in text, token
    assert "../../osp-workflow/protocol.md" in text
    assert "../../osp-triage/triage.md" in text


def test_bug_architecture_lane_has_the_tlarge_gates():
    text = read("skills/osp-bug/routes/bug-architecture.md")
    for token in (
        "T-large",
        "impact.md",
        "architecture-scan.md",
        "Mainline baseline",
        "P0 containment",
        "child Bug",
        "osp-architecture-design",
        "integrated acceptance",
        "Route checklist",
    ):
        assert token in text, token
    assert "Feature child" in text
    assert "3 without P0 containment" in text


def test_bug_architecture_lane_uses_the_new_lane_skills():
    text = read("skills/osp-bug/routes/bug-architecture.md")
    for token in (
        "osp-bug-framing",
        "osp-architecture-scan",
        "osp-baseline",
        "osp-doc-review",
        "osp-decompose",
        "osp-propagate",
        "osp-integrated-acceptance",
    ):
        assert token in text, token
    assert "TopoCodology" not in text


def test_triage_has_the_bug_rubric_and_budget():
    rubric = read("skills/osp-triage/triage.md")
    for token in (
        "Bug rubric",
        "Deviation source",
        "Root-cause locality",
        "Blast radius",
        "Fix reversibility",
        "Reproducibility",
        "Classification",
        "bug-agile.md",
        "bug-architecture.md",
    ):
        assert token in rubric, token
    skill = read("skills/osp-triage/references/osp-triage.md")
    assert "bug (T-small / T-medium)" in skill
    assert "bug (T-large)" in skill
    assert "3–4" in skill
    assert "severity" in skill.lower()


def test_protocol_has_bug_contracts_and_decision_routes():
    text = read("skills/osp-workflow/protocol.md")
    for token in (
        "Document tiers (Bug)",
        "Review matrix (Bug)",
        "Handoffs (Bug children)",
        "P0 containment (Bug)",
        "fix/K<n>",
        "duplicate-of",
    ):
        assert token in text, token
    assert "## Generic gate sequence" not in text
    assert "skills/osp-architecture/routes/architecture-decision.md" in text
    assert "skills/osp-algorithm/routes/algorithm-decision.md" in text
    assert "no execute/review code segment and no merge" in " ".join(text.split())


def test_t_small_batch_and_merge_queue_contracts():
    bug = " ".join(read("skills/osp-bug/routes/bug-agile.md").split())
    for token in (
        "Batch merge order",
        "dependency order",
        "one branch at a time",
        "refresh",
        "shared file/test surface",
    ):
        assert token in bug, token

    protocol = " ".join(read("skills/osp-workflow/protocol.md").split())
    for token in (
        "## Merge queue and cross-work-item refresh",
        "single merge queue",
        "base:<sha>",
        "stale",
        "T-small Bug batch merges one branch at a time",
    ):
        assert token in protocol, token

    merge = " ".join(read("skills/osp-pr/references/osp-merge.md").split())
    for token in (
        "## Merge queue",
        "one merge lands on an integration branch at a time",
        "base:<sha>",
        "stale",
        "Never rebase",
    ):
        assert token in merge, token

    dispatch = " ".join(read("skills/osp-triage/references/osp-dispatch.md").split())
    assert "same-file rule is a pre-check" in dispatch
    assert "refresh it onto the new head before its first pass" in dispatch

    implement = " ".join(read("skills/osp-build/references/osp-implement-spec.md").split())
    assert "Keep the ticket in the item's one worktree" in implement
    assert "No per-ticket merge exists" in implement
    assert "the worker lead commits the post-review batch" in implement


def test_bug_spec_template_has_required_sections_and_frontmatter():
    text = read("templates/spec/bug-spec.md")
    fields = frontmatter(text)
    for key in ("severity", "size", "size_history"):
        assert key in fields, key
    for heading in (
        "## Observed vs expected",
        "## Impact",
        "## Reproduction (RED)",
        "## Root cause",
        "## Fix scope",
        "## Regression (GREEN)",
        "## Mainline baseline (T-large only)",
        "## Acceptance criteria",
        "## Review",
        "## Write-back check",
    ):
        assert heading in text, heading
    assert text.index("## Root cause") < text.index("## Regression (GREEN)")


def test_help_and_readme_reference_the_bug_routes():
    help_text = read("skills/osp-status/references/osp-help.md")
    assert "**Bug** [BG]" in help_text
    assert "reproduction" in help_text
    assert "Bug workflow interface" not in help_text
    readme = read("docs/README.md")
    assert "skills/osp-bug/routes/bug-agile.md" in readme
    assert "P0" in readme
