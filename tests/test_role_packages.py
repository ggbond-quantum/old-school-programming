"""Role package validation tests (Slice A)."""

import textwrap
from pathlib import Path

from server.roles import scan_roles, validate_package

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "roles"

EXPECTED_ROLES = {
    "analyst",
    "architect",
    "builder",
    "dev",
    "engineer",
    "osp-analyst",
    "osp-architect",
    "pm",
    "reviewer",
    "ux-designer",
}

VALID_PACKAGE = """
[role]
id = "test-role"
name = "Test"
title = "Test Role"
icon = "T"
role = "Do test things."
identity = "A calm test double."
communication_style = "Terse."

[activation]
prepend = []
append = []
persistent_facts = []

[[menu]]
code = "TS"
description = "Test something"
prompt = "Run the test."
"""


def write_package(root: Path, dir_name: str, toml_text: str) -> Path:
    package = root / dir_name
    package.mkdir()
    (package / "role.toml").write_text(textwrap.dedent(toml_text), encoding="utf-8")
    (package / "SKILL.md").write_text("# Test role\n", encoding="utf-8")
    return package


def test_valid_package_has_no_errors(tmp_path):
    package = write_package(tmp_path, "test-role", VALID_PACKAGE)

    data, errors, warnings = validate_package(package, set())

    assert errors == []
    assert warnings == []
    assert data["role"]["id"] == "test-role"
    assert data["menu"][0]["code"] == "TS"


def test_missing_required_field_is_reported(tmp_path):
    broken = VALID_PACKAGE.replace('title = "Test Role"\n', "")
    package = write_package(tmp_path, "test-role", broken)

    data, errors, warnings = validate_package(package, set())

    assert data == {}
    assert any("title" in error for error in errors)


def test_menu_item_needs_exactly_one_action(tmp_path):
    ambiguous = VALID_PACKAGE.replace(
        'prompt = "Run the test."',
        'prompt = "Run the test."\nskill = "some-skill"',
    )
    package = write_package(tmp_path, "test-role", ambiguous)

    data, errors, warnings = validate_package(package, set())

    assert data == {}
    assert any("exactly one" in error for error in errors)


def test_unknown_capability_is_a_warning(tmp_path):
    with_capability = VALID_PACKAGE.replace(
        'prompt = "Run the test."',
        'capability = "missing-capability"',
    )
    package = write_package(tmp_path, "test-role", with_capability)

    data, errors, warnings = validate_package(package, {"help"})

    assert errors == []
    assert data["menu"][0]["capability"] == "missing-capability"
    assert any("missing-capability" in warning for warning in warnings)


def test_duplicate_role_id_is_rejected(tmp_path):
    write_package(tmp_path, "first", VALID_PACKAGE)
    write_package(tmp_path, "second", VALID_PACKAGE)

    roles, errors, warnings = scan_roles(tmp_path)

    assert list(roles) == ["test-role"]
    assert len(errors) == 1
    assert "duplicate" in errors[0].lower()


def test_all_shipped_packages_are_valid():
    roles, errors, warnings = scan_roles(ROLES)

    assert errors == [], errors
    assert warnings == [], warnings
    assert set(roles) == EXPECTED_ROLES
