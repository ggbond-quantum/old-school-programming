"""osp-tickets: the PM decomposition-decision skill, route pointers, boundaries."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REF = "skills/osp-tickets/SKILL.md"


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def flat(rel):
    return " ".join(read(rel).split())


def test_entry_has_four_sections_and_budgets():
    text = read("skills/osp-tickets/SKILL.md")
    headings = ["## Trigger", "## Procedure", "## Gates", "## Stop"]
    positions = [text.find(h) for h in headings]
    assert all(p >= 0 for p in positions), positions
    assert positions == sorted(positions)
    assert len(text.splitlines()) <= 120
    desc = next(
        line for line in text.splitlines() if line.startswith("description:")
    )
    assert len(desc.split(":", 1)[1].strip().strip("'").split()) <= 40


def test_triggers_cover_the_three_lanes():
    text = flat(REF)
    for token in (
        "T-medium",
        "T-large",
        "mvp-greenfield",
    ):
        assert token in text, token


def test_slice_validity_and_wide_refactor_exception():
    text = flat(REF)
    for token in (
        "blocked_by",
        "expand",
        "migrate",
        "contract",
    ):
        assert token in text, token


def test_coverage_skeleton_fields_and_ordering():
    text = flat(REF)
    for token in (
        "slice_of: K<n>",
        "`covers`",
        "`verify`",
        ".osp/plan.md",
    ):
        assert token in text, token


def test_skeleton_files_placement_naming_and_lifecycle():
    text = flat(REF)
    for token in (
        "`## Slice index`",
        "`docs/specs/`",
        "`<yyyy-mm-dd>-<slug>.md`",
        "`work_item: K<n>`",
        "`slice_of: K<n>`",
        "`item_branch`",
        "osp-spec",
    ):
        assert token in text, token


def test_spec_template_carries_optional_slice_keys():
    text = read("templates/spec/spec.md")
    for token in (
        "# slice_of:",
        "# size:",
        "# covers:",
        "# verify:",
        "# blocked_by:",
        "# item_branch:",
    ):
        assert token in text, token


def test_session_model():
    text = flat(REF)
    assert "--chat new" in text


def test_unified_slice_dispatch_pointers():
    dispatch = flat("skills/osp-dispatch/SKILL.md")
    assert "../osp-tickets/SKILL.md" in dispatch


def test_ownership_boundaries():
    text = flat(REF)
    for token in (
        "implement-spec",
        "osp-build",
        "osp-triage",
        "osp-dispatch",
    ):
        assert token in text, token


def test_routes_and_protocol_reference_osp_tickets():
    for rel in (
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-refactor.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
        "skills/osp-workflow/protocol.md",
    ):
        assert "osp-tickets" in read(rel), rel


def test_feature_agile_decomposition_sits_before_implement():
    text = read("skills/osp-feature/routes/feature-agile.md")
    section = text.split("## T-medium", 1)[1].split("\n## ", 1)[0]
    assert "osp-tickets" in section
    rows = [
        [c.strip() for c in line.strip().strip("|").split("|")]
        for line in section.splitlines()
        if re.match(r"^\| \d+ \|", line.strip())
    ]
    stages = [row[1].lower() for row in rows]
    decomposition = next(i for i, s in enumerate(stages) if "decomposition" in s)
    implement = next(i for i, s in enumerate(stages) if s == "implement")
    assert decomposition < implement, stages
    assert "Slice delivery" in rows[decomposition][3]
    assert "slice_of: K<n>" in rows[decomposition][3]


def test_pm_menu_names_osp_tickets_and_no_stale_decompose():
    soul = read("roles/pm/SOUL.md")
    assert "| `osp-tickets` |" in soul
    assert "| DC |" in soul
    assert not (REPO / "skills" / "osp-decompose").exists()
    for path in sorted((REPO / "roles").rglob("*.md")):
        assert "osp-decompose" not in path.read_text(encoding="utf-8"), path
