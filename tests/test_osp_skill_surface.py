"""K103/K109 skill surface: 36 registered skills, phase labels, merged references, contracts."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"

PHASES = {
    "Requirements & product": (
        "osp-problem-definition",
        "osp-prd",
        "osp-trd",
        "osp-decompose",
        "osp-feature",
        "osp-mvp",
    ),
    "Process & team": (
        "osp-triage",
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
        "osp-wizard",
    ),
    "Design & refactoring": (
        "osp-architecture",
        "osp-codebase-design",
        "osp-build",
        "osp-refactor",
        "osp-algorithm",
        "osp-sad",
        "osp-adr",
        "osp-spec",
        "old-school-programming",
        "serena",
    ),
    "Testing & quality": (
        "osp-bug",
        "osp-experiment",
        "osp-code-review",
        "osp-doc-review",
        "osp-integrated-acceptance",
        "osp-tdd",
    ),
}

MERGED = {
    "osp-problem-definition": (
        "grill",
        "brainstorming",
        "deep-recon",
        "advanced-elicitation",
    ),
    "osp-decompose": ("create-epics-and-stories",),
    "osp-triage": ("dispatch",),
    "osp-board": ("sprint-planning",),
    "osp-pr": ("merge",),
    "osp-init": ("bootstrap", "project-context", "customize"),
    "osp-status": ("help",),
    "osp-architecture": ("architecture-design", "architecture-scan"),
    "osp-codebase-design": ("domain-modeling", "prototype"),
    "osp-build": ("implement-spec",),
    "osp-bug": ("bug-framing",),
    "osp-code-review": ("receive-review",),
    "osp-integrated-acceptance": ("baseline",),
    "osp-tdd": ("qa-generate-e2e-tests",),
}

CONTRACTS = ("worklog", "extension")
REMOVED = ("osp-doc", "osp-product-brief", "osp-prfaq", "osp-ux")

TRIGGERS = {
    "old-school-programming": ("writing", "modifying code"),
    "osp-algorithm": ("algorithm", "metric", "baseline"),
    "osp-architecture": ("architecture", "scan", "spine"),
    "osp-arm": ("enforcement mode", "armed"),
    "osp-attention": ("attention", "ticket", "checkpoint"),
    "osp-board": ("board", "sprint"),
    "osp-bug": ("bug", "defect", "frame"),
    "osp-build": ("spec", "code", "multi-ticket"),
    "osp-code-review": ("review", "respond"),
    "osp-codebase-design": ("deep modules", "domain model", "prototype"),
    "osp-correct-course": ("mid-execution change",),
    "osp-decompose": ("epics",),
    "osp-adr": ("adr", "decision", "plain-language"),
    "osp-doc-review": ("review", "consistency"),
    "osp-propagate": ("propagate", "write-back"),
    "osp-experiment": ("experiment", "evidence"),
    "osp-feature": ("feature", "product behavior"),
    "osp-init": ("initialize", "bootstrap", "customization"),
    "osp-integrated-acceptance": ("integrated", "baseline", "acceptance"),
    "osp-mvp": ("mvp", "empty repository"),
    "osp-party-mode": ("party mode", "roundtable"),
    "osp-pr": ("pr", "merge"),
    "osp-prd": ("prd", "phase", "requirements"),
    "osp-sad": ("sad", "arc42", "decision log"),
    "osp-spec": ("spec", "implementation", "acceptance"),
    "osp-trd": ("trd", "technical route", "phase"),
    "osp-problem-definition": ("problem", "brainstorm", "deep recon", "pre-mortem"),
    "osp-refactor": ("refactor", "behavior-preserving"),
    "osp-retrospective": ("retrospective",),
    "osp-status": ("status", "usage guide"),
    "osp-tdd": ("test-driven", "end-to-end"),
    "osp-triage": ("triage", "dispatch"),
    "osp-watchdog": ("watchdog", "gate health", "circuit"),
    "osp-why": ("explain", "block"),
    "osp-wizard": ("wizard", "human"),
    "serena": ("code intelligence", "read-only"),
}


def description(name):
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("description:"):
            return line[len("description:"):].strip().strip("'")
    raise AssertionError(f"{name}: no description")


def test_exactly_the_36_expected_skills_are_registered():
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
            ref = SKILLS / owner / "references" / f"osp-{mode}.md"
            assert ref.is_file(), f"{owner}: {ref}"
            assert f"references/osp-{mode}.md" in text, f"{owner}: {mode}"


def test_internal_contracts_live_in_the_shared_directory():
    for name in CONTRACTS:
        assert (SKILLS / "osp-workflow" / f"osp-{name}.md").is_file(), name
        assert not (SKILLS / f"osp-{name}" / "SKILL.md").exists(), name


def test_attention_and_watchdog_have_full_references():
    for name in ("osp-attention", "osp-watchdog"):
        assert (SKILLS / name / "references" / f"{name}.md").is_file(), name


def test_removed_skills_are_gone():
    removed = {f"osp-{mode}" for modes in MERGED.values() for mode in modes}
    for name in removed:
        assert not (SKILLS / name).exists(), name
    for name in REMOVED:
        assert not (SKILLS / name).exists(), name
