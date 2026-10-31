"""Role package validation tests (Slice A)."""

import sqlite3
import textwrap
from pathlib import Path

import pytest

from server.db import init_db
from server.roles import scan_roles, sync_roles, validate_package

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


def test_duplicate_menu_code_is_rejected(tmp_path):
    duplicate = VALID_PACKAGE + """
[[menu]]
code = "TS"
description = "Test again"
prompt = "Run it again."
"""
    package = write_package(tmp_path, "test-role", duplicate)

    data, errors, warnings = validate_package(package, set())

    assert data == {}
    assert any("duplicate menu code 'TS'" in error for error in errors)


@pytest.mark.parametrize(
    ("action", "value"),
    [("skill", "123"), ("prompt", "false"), ("capability", "['help']")],
)
def test_menu_action_values_must_be_nonempty_strings(tmp_path, action, value):
    invalid = VALID_PACKAGE.replace(
        'prompt = "Run the test."', f"{action} = {value}"
    )
    package = write_package(tmp_path, "test-role", invalid)

    data, errors, warnings = validate_package(package, {"help"})

    assert data == {}
    assert any(f"{action} must be a non-empty string" in error for error in errors)


def test_sync_rolls_back_role_and_menu_when_menu_write_fails(tmp_path):
    package = write_package(tmp_path, "test-role", VALID_PACKAGE)
    conn = init_db(tmp_path / "roles.db")
    conn.row_factory = None
    sync_roles(conn, tmp_path)
    before_role = conn.execute(
        "SELECT name, title FROM roles WHERE id = 'test-role'"
    ).fetchone()
    before_menu = conn.execute(
        "SELECT code, description, prompt FROM role_menu WHERE role_id = 'test-role'"
    ).fetchall()
    conn.close()
    package.joinpath("role.toml").write_text(
        package.joinpath("role.toml")
        .read_text(encoding="utf-8")
        .replace('name = "Test"', 'name = "Changed"'),
        encoding="utf-8",
    )

    class FailingConnection(sqlite3.Connection):
        def executemany(self, statement, parameters):
            raise sqlite3.IntegrityError("simulated menu write failure")

    failing = sqlite3.connect(tmp_path / "roles.db", factory=FailingConnection)
    try:
        with pytest.raises(sqlite3.IntegrityError, match="simulated menu write"):
            sync_roles(failing, tmp_path)
    finally:
        failing.close()

    conn = sqlite3.connect(tmp_path / "roles.db")
    try:
        after_role = conn.execute(
            "SELECT name, title FROM roles WHERE id = 'test-role'"
        ).fetchone()
        after_menu = conn.execute(
            "SELECT code, description, prompt FROM role_menu WHERE role_id = 'test-role'"
        ).fetchall()
    finally:
        conn.close()
    assert after_role == before_role
    assert after_menu == before_menu


def test_init_db_adds_active_to_an_existing_roles_table(tmp_path):
    db_path = tmp_path / "roles.db"
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE roles (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            title TEXT NOT NULL,
            icon TEXT NOT NULL,
            role TEXT NOT NULL,
            identity TEXT NOT NULL,
            communication_style TEXT NOT NULL,
            principles TEXT NOT NULL DEFAULT '[]',
            activation_prepend TEXT NOT NULL DEFAULT '[]',
            activation_append TEXT NOT NULL DEFAULT '[]',
            persistent_facts TEXT NOT NULL DEFAULT '[]',
            source_path TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )"""
    )
    conn.execute(
        "INSERT INTO roles (id, name, title, icon, role, identity, "
        "communication_style, source_path, updated_at) "
        "VALUES ('legacy', 'Legacy', 'Role', 'L', 'r', 'i', 'c', 'p', 'now')"
    )
    conn.commit()
    conn.close()

    conn = init_db(db_path)
    try:
        row = conn.execute(
            "SELECT id, active FROM roles WHERE id = 'legacy'"
        ).fetchone()
    finally:
        conn.close()

    assert tuple(row) == ("legacy", 1)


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
