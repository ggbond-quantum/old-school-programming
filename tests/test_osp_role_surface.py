"""K106 role surface: exactly eight roles, no removed-role casting."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROLES = REPO / "roles"

EXPECTED = {
    "algo-designer",
    "am",
    "architect",
    "builder",
    "engineer",
    "pm",
    "reviewer",
    "ui-designer",
}
REMOVED = {"b-analyst", "ux-designer", "dev"}


def read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_exactly_eight_role_packages():
    names = {path.parent.name for path in ROLES.glob("*/role.toml")}
    assert names == EXPECTED, names ^ EXPECTED
    for name in EXPECTED:
        assert (ROLES / name / "SKILL.md").is_file(), name


def test_removed_roles_are_gone():
    for name in REMOVED:
        assert not (ROLES / name).exists(), name


def test_active_routes_do_not_cast_removed_roles():
    files = (
        "roles/pm/SKILL.md",
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-architecture.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
        "skills/osp-architecture/references/osp-architecture.md",
        "skills/osp-architecture/routes/architecture-decision.md",
        "skills/osp-workflow/roundtable.md",
    )
    for rel in files:
        text = read(rel)
        for name in ("b-analyst", "ux-designer"):
            assert name not in text, f"{rel}: {name}"
        assert "`dev`" not in text, f"{rel}: dev"


def test_party_mode_casting_only_names_existing_roles():
    text = read("skills/osp-party-mode/references/osp-party-mode.md")
    section = text.split("## Cast the room", 1)[1].split("## Activation", 1)[0]
    cast = set(re.findall(r"`([a-z][a-z0-9-]+)`", section))
    assert cast, "no casting roles found"
    assert cast <= EXPECTED, cast - EXPECTED


def test_sad_role_table_uses_the_eight_roles():
    text = read("docs/sad/05_building_block_view.md")
    section = text.split("### BB2 — Role packages", 1)[1].split(
        "**Package contents:**", 1)[0]
    rows = "\n".join(line for line in section.splitlines() if line.startswith("|"))
    for name in REMOVED:
        assert f"`{name}`" not in rows, name
    for name in EXPECTED:
        assert f"`{name}`" in rows, name
