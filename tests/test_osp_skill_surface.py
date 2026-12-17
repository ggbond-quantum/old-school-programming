"""Skill surface: 38 registered skills, phase labels, merged references, contracts."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"

PHASES = {
    "Requirements & product": (
        "osp-problem-definition",
        "osp-prd",
        "osp-trd",
        "osp-feature",
        "osp-mvp",
    ),
    "Process & team": (
        "osp-triage",
        "osp-dispatch",
        "osp-attention",
        "osp-watchdog",
        "osp-board",
        "osp-pr",
        "osp-propagate",
        "osp-init",
        "osp-status",
        "osp-why",
        "osp-arm",
        "osp-correct-course",
        "osp-retrospective",
        "osp-party-mode",
        "osp-tickets",
    ),
    "Design & refactoring": (
        "osp-architecture",
        "osp-architecture-design",
        "osp-codebase-design",
        "osp-build",
        "osp-refactor",
        "osp-algorithm",
        "osp-sad",
        "osp-adr",
        "osp-spec",
        "serena",
    ),
    "Testing & quality": (
        "osp-bug",
        "osp-bug-framing",
        "osp-experiment",
        "osp-code-review",
        "osp-receive-review",
        "osp-doc-review",
        "osp-integrated-acceptance",
    ),
}

MERGED = {
    "osp-problem-definition": (
        "grill",
        "brainstorming",
        "repeat",
    ),
    "osp-board": ("sprint-planning",),
    "osp-pr": ("merge",),
    "osp-init": ("project-context", "customize"),
    "osp-status": ("help",),
    "osp-codebase-design": ("domain-modeling", "prototype"),
    "osp-build": ("implement-spec", "tdd", "qa-generate-e2e-tests"),
    "osp-integrated-acceptance": ("baseline",),
}

CONTRACTS = ("worklog",)
REMOVED = (
    "osp-doc",
    "osp-product-brief",
    "osp-prfaq",
    "osp-ux",
    "osp-wizard",
)

TRIGGERS = {
    "osp-algorithm": ("algorithm", "pseudocode", "complexity"),
    "osp-architecture": ("architecture", "diagram", "c4"),
    "osp-architecture-design": ("architecture", "spine", "adr"),
    "osp-arm": ("enforcement mode", "armed"),
    "osp-attention": ("attention", "ticket", "checkpoint"),
    "osp-board": ("board", "sprint"),
    "osp-bug": ("bug", "defect", "frame"),
    "osp-bug-framing": ("bug", "frame", "expectation"),
    "osp-build": ("spec", "code", "multi-ticket", "test-driven", "end-to-end"),
    "osp-code-review": ("review", "findings"),
    "osp-codebase-design": ("deep modules", "domain model", "prototype"),
    "osp-correct-course": ("mid-execution change",),
    "osp-adr": ("adr", "decision", "plain-language"),
    "osp-dispatch": ("dispatch", "handoff", "worktree", "placement"),
    "osp-doc-review": ("review", "consistency"),
    "osp-propagate": ("propagate", "write-back"),
    "osp-experiment": ("experiment", "evidence"),
    "osp-feature": ("feature", "product behavior"),
    "osp-init": ("initialize", "customization"),
    "osp-integrated-acceptance": ("integrated", "baseline", "acceptance"),
    "osp-mvp": ("mvp", "empty repository"),
    "osp-party-mode": ("party mode", "roundtable"),
    "osp-pr": ("pr", "merge"),
    "osp-prd": ("prd", "phase", "requirements"),
    "osp-sad": ("sad", "arc42", "decision log"),
    "osp-spec": ("spec", "implementation", "acceptance"),
    "osp-trd": ("trd", "technical route", "phase"),
    "osp-problem-definition": ("problem", "brainstorm", "grill"),
    "osp-refactor": ("refactor", "refactor brief", "characterization"),
    "osp-receive-review": ("review", "respond"),
    "osp-retrospective": ("retrospective",),
    "osp-status": ("status", "usage guide"),
    "osp-tickets": ("decompose", "slice", "tickets"),
    "osp-triage": ("triage", "dispatch"),
    "osp-watchdog": ("watchdog", "gate health", "circuit"),
    "osp-why": ("explain", "block"),
    "serena": ("code intelligence", "grep"),
}


def description(name):
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("description:"):
            return line[len("description:"):].strip().strip("'")
    raise AssertionError(f"{name}: no description")


def test_exactly_the_38_expected_skills_are_registered():
    names = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
    expected = {name for names in PHASES.values() for name in names}
    assert names == expected, names ^ expected


def test_every_description_starts_with_its_phase_label():
    for phase, names in PHASES.items():
        for name in names:
            assert description(name).startswith(f"[{phase}]"), name


def test_every_owner_description_keeps_the_absorbed_triggers():
    for name, words in TRIGGERS.items():
        text = description(name).lower()
        for word in words:
            assert word in text, f"{name}: {word}"


def test_every_merged_reference_exists_and_is_listed():
    for owner, modes in MERGED.items():
        text = (SKILLS / owner / "SKILL.md").read_text(encoding="utf-8")
        for mode in modes:
            ref = SKILLS / owner / "references" / f"{mode}.md"
            assert ref.is_file(), f"{owner}: {ref}"
            assert f"references/{mode}.md" in text, f"{owner}: {mode}"


def test_triage_dispatch_mode_points_to_the_dispatch_skill():
    """The dispatch execution mechanics live in skills/osp-dispatch/SKILL.md."""
    text = (SKILLS / "osp-triage" / "SKILL.md").read_text(encoding="utf-8")
    assert "../osp-dispatch/SKILL.md" in text
    assert (SKILLS / "osp-dispatch" / "SKILL.md").is_file()
    assert not (SKILLS / "osp-triage" / "references" / "osp-dispatch.md").exists()


def test_internal_contracts_live_in_the_shared_directory():
    for name in CONTRACTS:
        assert (SKILLS / "osp-workflow" / f"{name}.md").is_file(), name
        assert not (SKILLS / f"osp-{name}" / "SKILL.md").exists(), name


def test_attention_and_watchdog_own_their_contracts():
    for name in ("osp-attention", "osp-watchdog"):
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        assert "## Procedure" in text and "## Stop" in text, name
        assert not (SKILLS / name / "references" / f"osp-{name}.md").exists(), name


def test_removed_skills_are_gone():
    removed = {f"osp-{mode}" for modes in MERGED.values() for mode in modes}
    for name in removed:
        assert not (SKILLS / name).exists(), name
    for name in REMOVED:
        assert not (SKILLS / name).exists(), name
