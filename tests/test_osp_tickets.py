"""osp-tickets: the PM decomposition-decision skill, route pointers, boundaries."""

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
        "mvp-greenfield stage 8",
    ):
        assert token in text, token


def test_slice_validity_and_wide_refactor_exception():
    text = flat(REF)
    for token in (
        "blocked_by",
        "expand -> migrate batches -> contract",
    ):
        assert token in text, token


def test_coverage_skeleton_fields_and_ordering():
    text = flat(REF)
    for token in (
        "parent: K<n>",
        "`covers`",
        "`verify`",
        ".osp/plan.md",
    ):
        assert token in text, token


def test_skeleton_files_placement_naming_and_lifecycle():
    text = flat(REF)
    for token in (
        "`## Child index`",
        "`docs/specs/`",
        "`<yyyy-mm-dd>-<slug>.md`",
        "`work_item: K<parent>`",
        "`parent: K<parent>`",
        "`parent_branch`",
        "osp-spec",
    ):
        assert token in text, token


def test_spec_template_carries_optional_child_keys():
    text = read("templates/spec/spec.md")
    for token in (
        "# parent:",
        "# size:",
        "# covers:",
        "# verify:",
        "# blocked_by:",
        "# parent_branch:",
    ):
        assert token in text, token


def test_session_model():
    text = flat(REF)
    assert "--chat new" in text


def test_unified_slice_dispatch_pointers():
    dispatch = flat("skills/osp-dispatch/SKILL.md")
    assert "is not dispatched" not in dispatch
    assert "../osp-tickets/SKILL.md" in dispatch
    git = flat("skills/osp-workflow/delivery-git.md")
    assert "an MVP child Spec/plan carries" not in git
    for rel in (
        "skills/osp-build/SKILL.md",
        "skills/osp-build/references/implement-spec.md",
    ):
        text = flat(rel)
        assert "child of a T-large" not in text, rel
        assert "T-medium, T-large, or MVP" in text, rel
    impl = flat("skills/osp-build/references/implement-spec.md")
    assert "and no worktree" not in impl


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
    t_medium = " ".join(
        read("skills/osp-feature/routes/feature-agile.md")
        .split("## T-medium", 1)[1]
        .split()
    )
    assert "osp-tickets" in t_medium
    assert t_medium.index("decomposition") < t_medium.index("| implement |")
    assert "Child delivery" in t_medium
    assert "parent: K<n>" in t_medium


def test_mvp_invokes_osp_tickets_and_keeps_caps():
    text = flat("skills/osp-mvp/routes/mvp-greenfield.md")
    assert "osp-tickets" in text


def test_pm_menu_names_osp_tickets_and_no_stale_decompose():
    soul = read("roles/pm/SOUL.md")
    assert "| `osp-tickets` |" in soul
    assert "| DC |" in soul
    assert not (REPO / "skills" / "osp-decompose").exists()
    for path in sorted((REPO / "roles").rglob("*.md")):
        assert "osp-decompose" not in path.read_text(encoding="utf-8"), path
