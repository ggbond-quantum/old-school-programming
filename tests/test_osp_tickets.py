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
        "independently verifiable behaviors",
        "one fresh builder context",
        "single-root-cause Bug fix stays one batch",
        "1 foundation + 2-5 vertical-slice children, <=6 total",
    ):
        assert token in text, token


def test_slice_validity_and_wide_refactor_exception():
    text = flat(REF)
    for token in (
        "narrow complete path through all layers",
        "independently demoable/verifiable",
        "its own verification command",
        "Prefactor work runs first",
        "blocked_by",
        "expand -> migrate batches -> contract",
        "never slices into vertical behavior slices",
    ):
        assert token in text, token


def test_coverage_skeleton_fields_and_ordering():
    text = flat(REF)
    for token in (
        "covered by a slice or explicitly deferred with an owner",
        "No orphan slice",
        "dependency first, then risk, then value",
        "parent: K<n>",
        "`covers`",
        "`verify`",
        "the parent branch",
        "acceptance theme",
        ".osp/plan.md",
    ):
        assert token in text, token


def test_skeleton_files_placement_naming_and_lifecycle():
    text = flat(REF)
    for token in (
        "draft-state Spec file, not a new artifact type",
        "the template owns the field list",
        "flat `docs/specs/`, the same directory as every Spec",
        "No per-parent subdirectory and no skeleton body inside the parent Spec",
        "`## Child index` link table",
        "the canonical `<yyyy-mm-dd>-<slug>.md` per the doc-system contract",
        "Parentage lives in front-matter, never in the filename",
        "`work_item: K<parent>`",
        "`parent: K<parent>`",
        "`parent_branch`",
        "osp-spec",
        "before that slice's implement dispatch",
        "freezes at acceptance",
    ):
        assert token in text, token


def test_spec_template_carries_optional_child_keys():
    text = read("templates/spec/spec.md")
    for token in (
        "stays the parent K",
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
    for token in (
        "--chat new",
        "item worktree",
        "sequentially",
        "one writer per worktree",
        "never gets its own K number, branch, or worktree",
        "One slice = one session",
        "T-medium, T-large, and MVP alike",
        "the parent's verification runs after each slice",
        "the parent merges once at close",
    ):
        assert token in text, token


def test_unified_slice_dispatch_pointers():
    dispatch = flat("skills/osp-workflow/dispatch.md")
    assert "is not dispatched" not in dispatch
    assert "slice session model" in dispatch
    assert "../osp-tickets/SKILL.md" in dispatch
    git = flat("skills/osp-workflow/delivery-git.md")
    assert "any child Spec/plan carrying `parent: K<n>`" in git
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
    assert "parent item's worktree" in impl


def test_bug_refactor_gates_carry_defect_path_exception():
    bug = read("skills/osp-bug/routes/bug-refactor.md")
    gates = bug.split("## T-large refactor lane gates", 1)[1]
    assert "except the marked defect path" in gates


def test_ownership_boundaries():
    text = flat(REF)
    for token in (
        "implement-spec",
        "osp-build",
        "osp-triage",
        "dispatch.md",
        "never implements, dispatches, or re-grades size",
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


def test_refactor_lanes_allow_multiple_tickets_and_keep_one_merge():
    feature = flat("skills/osp-feature/routes/feature-refactor.md")
    bug = flat("skills/osp-bug/routes/bug-refactor.md")
    assert "one or more final behavior tickets" in feature
    assert "No child Ks" in feature
    assert "No child Ks" in bug
    assert "one parent branch" in feature
    assert "one parent branch" in bug
    assert "single-root-cause fix stays one batch" in bug


def test_mvp_invokes_osp_tickets_and_keeps_caps():
    text = flat("skills/osp-mvp/routes/mvp-greenfield.md")
    assert "osp-tickets" in text
    assert "Exactly one foundation child" in text
    assert "Two to five vertical-slice children" in text
    assert "six children in total at most" in text


def test_pm_menu_names_osp_tickets_and_no_stale_decompose():
    soul = read("roles/pm/SOUL.md")
    assert "| `osp-tickets` |" in soul
    assert "| DC |" in soul
    assert not (REPO / "skills" / "osp-decompose").exists()
    for path in sorted((REPO / "roles").rglob("*.md")):
        assert "osp-decompose" not in path.read_text(encoding="utf-8"), path
