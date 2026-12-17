"""Bug workflow route: entry, lanes, rubric, protocol, and template contracts."""

from pathlib import Path

from scripts.osp_docs_index import parse_front_matter

REPO = Path(__file__).resolve().parents[1]


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def test_bug_entry_is_the_full_workflow():
    entry = read("skills/osp-bug/SKILL.md")
    text = entry
    assert "routes/bug-agile.md" in text
    assert "routes/bug-refactor.md" in text
    assert "severity" in text.lower()
    assert "Experiment child" in text
    assert "Feature child" in text
    assert "../osp-workflow/protocol.md" in text
    assert "../osp-triage/triage.md" in text
    assert "## Handoff" not in text
    assert "## Stage handoff" not in text
    fields = parse_front_matter(entry)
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
        "osp-build",
        "fix/",
        "Route checklist",
    ):
        assert token in text, token
    assert "../../osp-workflow/protocol.md" in text
    assert "../../osp-triage/triage.md" in text


LANE = "skills/osp-refactor/references/tlarge-lane.md"


def test_bug_refactor_lane_has_the_tlarge_gates():
    text = read("skills/osp-bug/routes/bug-refactor.md") + read(LANE)
    for token in (
        "T-large",
        "## Refactor brief",
        "## Behavior baseline",
        "P0",
        "osp-architecture-design",
        "acceptance",
        "Route checklist",
    ):
        assert token in text, token
    assert "Feature child" in text


def test_bug_refactor_lane_uses_the_lane_skills():
    text = read("skills/osp-bug/routes/bug-refactor.md") + read(LANE)
    for token in (
        "osp-bug-framing",
        "osp-refactor",
        "baseline mode",
        "osp-doc-review",
        "osp-propagate",
        "osp-integrated-acceptance",
    ):
        assert token in text, token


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
        "bug-refactor.md",
    ):
        assert token in rubric, token
    skill = read("skills/osp-triage/SKILL.md")
    budget_rows = [
        line for line in skill.splitlines() if line.startswith("| bug")
    ]
    assert any("T-small" in row and "T-medium" in row for row in budget_rows)
    large_rows = [row for row in budget_rows if "T-large" in row]
    assert large_rows, "no T-large bug budget row"
    total = large_rows[0].rstrip().rstrip("|").split("|")[-1]
    assert "3" in total and "4" in total
    assert "severity" in skill.lower()


def test_protocol_has_bug_contracts():
    doc_system = read("skills/osp-workflow/doc-system.md")
    review = read("skills/osp-workflow/review.md")
    git = read("skills/osp-workflow/delivery-git.md")
    bug = read("skills/osp-bug/SKILL.md")
    assert "Document tiers (Bug)" in doc_system
    assert "Review matrix (Bug)" in review
    assert "fix/K<n>" in git
    for token in (
        "## Child handoffs",
        "wake condition",
        "P0 containment (Bug)",
        "duplicate-of",
    ):
        assert token in bug, token


def test_t_small_batch_and_merge_queue_contracts():
    bug = " ".join(read("skills/osp-bug/routes/bug-agile.md").split())
    for token in (
        "Batch merge order",
        "dependency order",
        "refresh",
        "shared",
        "surface",
    ):
        assert token in bug, token

    git = " ".join(read("skills/osp-workflow/delivery-git.md").split())
    for token in (
        "## Merge queue and cross-work-item refresh",
        "single",
        "base:<sha>",
        "stale",
    ):
        assert token in git, token
    assert "merge queue" in git.lower()

    merge = " ".join(read("skills/osp-pr/references/merge.md").split())
    for token in (
        "## Merge queue",
        "base:<sha>",
        "stale",
    ):
        assert token in merge, token


def test_bug_spec_template_has_required_sections_and_frontmatter():
    text = read("templates/spec/bug-spec.md")
    fields = parse_front_matter(text)
    for key in ("severity", "size", "size_history"):
        assert key in fields, key
    for heading in (
        "## Observed vs expected",
        "## Impact",
        "## Reproduction (RED)",
        "## Root cause",
        "## Fix scope",
        "## Regression (GREEN)",
        "## Behavior baseline (T-large only)",
        "## Acceptance criteria",
        "## Review",
        "## Write-back check",
    ):
        assert heading in text, heading
    assert text.index("## Root cause") < text.index("## Regression (GREEN)")


def test_help_and_readme_reference_the_bug_routes():
    help_text = read("skills/osp-status/references/help.md")
    assert "**Bug** [BG]" in help_text
    assert "reproduction" in help_text
    readme = read("docs/README.md")
    assert "skills/osp-bug/routes/bug-agile.md" in readme
    assert "P0" in readme
