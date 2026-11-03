"""Role package loading, validation, and indexing.

A role package is a directory under ``roles/`` holding ``role.toml`` and
``SKILL.md``. Validation reads files only; the index functions write to the
local SQLite store. Nothing here touches the network.
"""

import json
import re
import tomllib
from datetime import datetime, timezone
from pathlib import Path

REQUIRED_ROLE_FIELDS = (
    "id",
    "name",
    "title",
    "icon",
    "role",
    "identity",
    "communication_style",
)

MENU_ACTIONS = ("skill", "prompt", "capability")

CAPABILITIES_DIR_NAME = "_capabilities"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def known_capabilities(capabilities_dir: Path) -> set[str]:
    """Return the capability names available as shared documents."""
    if not capabilities_dir.is_dir():
        return set()
    return {path.stem for path in capabilities_dir.glob("*.md")}


def validate_package(
    package_dir: Path, capabilities: set[str]
) -> tuple[dict, list[str], list[str]]:
    """Validate one role package.

    Returns ``(data, errors, warnings)``. ``data`` is empty when the package
    has errors; ``warnings`` do not block loading.
    """
    errors: list[str] = []
    warnings: list[str] = []

    toml_path = package_dir / "role.toml"
    skill_path = package_dir / "SKILL.md"

    if not toml_path.is_file():
        return {}, [f"{package_dir.name}: missing role.toml"], warnings
    if not skill_path.is_file():
        errors.append(f"{package_dir.name}: missing SKILL.md")

    try:
        with toml_path.open("rb") as handle:
            raw = tomllib.load(handle)
    except tomllib.TOMLDecodeError as exc:
        return {}, [f"{package_dir.name}: role.toml is not valid TOML ({exc})"], warnings

    role = raw.get("role")
    if not isinstance(role, dict):
        return {}, [f"{package_dir.name}: missing [role] section"], warnings

    for field in REQUIRED_ROLE_FIELDS:
        value = role.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{package_dir.name}: missing required field [role].{field}")

    principles = role.get("principles", [])
    if not isinstance(principles, list):
        errors.append(f"{package_dir.name}: [role].principles must be a list")

    activation = raw.get("activation", {})
    if not isinstance(activation, dict):
        errors.append(f"{package_dir.name}: [activation] must be a table")
        activation = {}
    for field in ("prepend", "append", "persistent_facts"):
        if not isinstance(activation.get(field, []), list):
            errors.append(f"{package_dir.name}: [activation].{field} must be a list")

    menu = raw.get("menu", [])
    if not isinstance(menu, list):
        errors.append(f"{package_dir.name}: [[menu]] must be an array of tables")
        menu = []

    menu_codes = set()
    for index, item in enumerate(menu, start=1):
        if not isinstance(item, dict):
            errors.append(f"{package_dir.name}: menu item {index} is not a table")
            continue
        for field in ("code", "description"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"{package_dir.name}: menu item {index} needs {field}")
        code = item.get("code")
        if isinstance(code, str) and code.strip():
            if code in menu_codes:
                errors.append(
                    f"{package_dir.name}: menu item {index} has duplicate "
                    f"menu code '{code}'"
                )
            menu_codes.add(code)
        actions = [name for name in MENU_ACTIONS if name in item]
        if len(actions) != 1:
            errors.append(
                f"{package_dir.name}: menu item {index} needs exactly one of "
                f"{', '.join(MENU_ACTIONS)}"
            )
        for action in actions:
            value = item[action]
            if not isinstance(value, str) or not value.strip():
                errors.append(
                    f"{package_dir.name}: menu item {index} {action} must be "
                    "a non-empty string"
                )
        if (
            isinstance(item.get("capability"), str)
            and item["capability"] not in capabilities
        ):
            warnings.append(
                f"{package_dir.name}: menu item {index} references unknown "
                f"capability '{item['capability']}'"
            )

    if errors:
        return {}, errors, warnings

    data = {
        "id": role["id"],
        "role": role,
        "activation": {
            "prepend": activation.get("prepend", []),
            "append": activation.get("append", []),
            "persistent_facts": activation.get("persistent_facts", []),
        },
        "menu": menu,
        "source_path": str(package_dir),
    }
    return data, errors, warnings


def sync_roles(conn, roles_dir: Path) -> dict:
    """Upsert every valid package into the database.

    A package with errors keeps its previous row. A package whose content did
    not change is left untouched, so a second sync reports nothing updated.
    """
    roles, errors, warnings = scan_roles(roles_dir)
    added = 0
    updated = 0
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    profile_columns = (
        "name",
        "title",
        "icon",
        "role",
        "identity",
        "communication_style",
        "principles",
        "activation_prepend",
        "activation_append",
        "persistent_facts",
        "source_path",
    )

    for role_id, data in roles.items():
        profile = data["role"]
        activation = data["activation"]
        new_profile = (
            profile["name"],
            profile["title"],
            profile["icon"],
            profile["role"],
            profile["identity"],
            profile["communication_style"],
            json.dumps(profile.get("principles", []), ensure_ascii=False),
            json.dumps(activation["prepend"], ensure_ascii=False),
            json.dumps(activation["append"], ensure_ascii=False),
            json.dumps(activation["persistent_facts"], ensure_ascii=False),
            data["source_path"],
        )
        new_menu = tuple(
            (
                item["code"],
                item["description"],
                item.get("skill"),
                item.get("prompt"),
                item.get("capability"),
            )
            for item in data["menu"]
        )

        existing = conn.execute(
            f"SELECT {', '.join(profile_columns)}, active FROM roles WHERE id = ?",
            (role_id,),
        ).fetchone()
        if existing is not None:
            old_menu = tuple(
                tuple(row)
                for row in conn.execute(
                    """
                    SELECT code, description, skill, prompt, capability
                    FROM role_menu WHERE role_id = ? ORDER BY sort_order
                    """,
                    (role_id,),
                ).fetchall()
            )
            if (
                tuple(existing)[:-1] == new_profile
                and old_menu == new_menu
                and existing[-1]
            ):
                continue

        with conn:
            conn.execute(
                """
                INSERT INTO roles (
                    id, name, title, icon, role, identity, communication_style,
                    principles, activation_prepend, activation_append,
                    persistent_facts, source_path, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    title = excluded.title,
                    icon = excluded.icon,
                    role = excluded.role,
                    identity = excluded.identity,
                    communication_style = excluded.communication_style,
                    principles = excluded.principles,
                    activation_prepend = excluded.activation_prepend,
                    activation_append = excluded.activation_append,
                    persistent_facts = excluded.persistent_facts,
                    source_path = excluded.source_path,
                    updated_at = excluded.updated_at,
                    active = 1
                """,
                (role_id, *new_profile, now),
            )
            conn.execute("DELETE FROM role_menu WHERE role_id = ?", (role_id,))
            conn.executemany(
                """
                INSERT INTO role_menu (
                    role_id, code, description, skill, prompt, capability, sort_order
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (role_id, *item, order)
                    for order, item in enumerate(new_menu, start=1)
                ],
            )
        if existing is None:
            added += 1
        else:
            updated += 1

    stored_roles = conn.execute(
        "SELECT id, source_path FROM roles WHERE active = 1"
    ).fetchall()
    for role_id, source_path in stored_roles:
        package_dir = Path(source_path)
        if package_dir.parent == roles_dir and not package_dir.is_dir():
            with conn:
                conn.execute(
                    "UPDATE roles SET active = 0 WHERE id = ?", (role_id,)
                )

    return {
        "added": added,
        "updated": updated,
        "errors": errors,
        "warnings": warnings,
    }


def _role_row_to_dict(row) -> dict:
    principles = json.loads(row["principles"])
    return {
        "id": row["id"],
        "name": row["name"],
        "title": row["title"],
        "icon": row["icon"],
        "role": row["role"],
        "identity": row["identity"],
        "communication_style": row["communication_style"],
        "principles": principles,
        "menu_count": row["menu_count"],
        "source_path": row["source_path"],
        "updated_at": row["updated_at"],
    }


def list_roles(conn) -> list[dict]:
    """Return every indexed role with its menu count."""
    rows = conn.execute(
        """
        SELECT r.*, (
            SELECT COUNT(*) FROM role_menu m WHERE m.role_id = r.id
        ) AS menu_count
        FROM roles r
        WHERE r.active = 1
        ORDER BY r.id
        """
    ).fetchall()
    return [_role_row_to_dict(row) for row in rows]


def get_role(conn, role_id: str) -> dict | None:
    """Return one role profile with its ordered menu, or ``None``."""
    row = conn.execute(
        """
        SELECT r.*, (
            SELECT COUNT(*) FROM role_menu m WHERE m.role_id = r.id
        ) AS menu_count
        FROM roles r
        WHERE r.id = ? AND r.active = 1
        """,
        (role_id,),
    ).fetchone()
    if row is None:
        return None

    profile = _role_row_to_dict(row)
    profile["activation"] = {
        "prepend": json.loads(row["activation_prepend"]),
        "append": json.loads(row["activation_append"]),
        "persistent_facts": json.loads(row["persistent_facts"]),
    }
    menu_rows = conn.execute(
        """
        SELECT code, description, skill, prompt, capability
        FROM role_menu
        WHERE role_id = ?
        ORDER BY sort_order
        """,
        (role_id,),
    ).fetchall()
    profile["menu"] = [dict(menu_row) for menu_row in menu_rows]
    return profile


def load_activation_bundle(
    conn,
    role_id: str,
    root: Path,
    log_limit: int = 5,
    adr_limit: int = 5,
    excerpt_chars: int = 1200,
) -> dict | None:
    """Build everything a dispatched role needs to activate.

    Returns ``None`` when the role is unknown.
    """
    from server.worklogs import list_worklogs

    profile = get_role(conn, role_id)
    if profile is None:
        return None

    skill_path = Path(profile["source_path"]) / "SKILL.md"
    skill_md = skill_path.read_text(encoding="utf-8") if skill_path.is_file() else ""

    return {
        "profile": profile,
        "skill_md": skill_md,
        "worklogs": list_worklogs(conn, role_id, log_limit),
        "adrs": latest_adrs(root / "docs" / "adr", adr_limit),
        "context_excerpt": read_context_excerpt(
            root / ".osp" / "context" / "architecture.md", excerpt_chars
        ),
    }


def latest_adrs(adr_dir: Path, limit: int) -> list[dict]:
    """Return the newest ADR files, newest name first, with their titles."""
    if not adr_dir.is_dir():
        return []
    entries = []
    for path in sorted(adr_dir.glob("*.md"), reverse=True)[:limit]:
        title = ""
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        entries.append(
            {
                "name": path.name,
                "title": title or path.stem,
                "path": f"docs/adr/{path.name}",
            }
        )
    return entries


def read_context_excerpt(path: Path, limit: int) -> str:
    """Return the first ``limit`` characters of the project context, if any."""
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()[:limit]


class RoleRenameError(Exception):
    """A refusal with the HTTP status the API should return."""

    def __init__(self, detail: str, status_code: int = 400):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def _runs_containing(conn, role_id: str) -> list[tuple[int, list[str]]]:
    found = []
    for row in conn.execute("SELECT id, roles FROM workflow_runs").fetchall():
        try:
            roles_list = json.loads(row["roles"])
        except (TypeError, json.JSONDecodeError):
            continue
        if isinstance(roles_list, list) and role_id in roles_list:
            found.append((row["id"], roles_list))
    return found


def rename_role(
    conn, role_id: str, new_id: str, root: Path, dry_run: bool = False
) -> dict:
    """Move every role reference from ``role_id`` to ``new_id``.

    The SQLite index and operational records move in one transaction. The
    package directory and JSONL ledger are moved by the CLI; this function
    only checks that the role belongs to the project's ``roles/`` directory.
    """
    if not SLUG_RE.match(new_id or ""):
        raise RoleRenameError(
            f"ROLE_ID_INVALID: '{new_id}' is not a lowercase slug"
        )
    if role_id == new_id:
        raise RoleRenameError("ROLE_ID_SAME: the new id equals the old id")

    old = conn.execute(
        "SELECT * FROM roles WHERE id = ? AND active = 1", (role_id,)
    ).fetchone()
    if old is None:
        raise RoleRenameError(f"unknown role '{role_id}'", 404)
    if (
        conn.execute("SELECT 1 FROM roles WHERE id = ?", (new_id,)).fetchone()
        is not None
    ):
        raise RoleRenameError(
            f"ROLE_TARGET_EXISTS: '{new_id}' already exists", 409
        )

    source_parent = Path(old["source_path"]).parent.resolve()
    project_roles = (Path(root) / "roles").resolve()
    if source_parent != project_roles:
        raise RoleRenameError(
            "ROLE_MIGRATION_SCOPE: only project roles can be migrated; "
            "runtime/default roles are read-only",
            409,
        )

    runs = _runs_containing(conn, role_id)
    updated = {
        "menu": conn.execute(
            "SELECT COUNT(*) FROM role_menu WHERE role_id = ?", (role_id,)
        ).fetchone()[0],
        "worklogs": conn.execute(
            "SELECT COUNT(*) FROM worklogs WHERE role_id = ?", (role_id,)
        ).fetchone()[0],
        "commit_requests": conn.execute(
            "SELECT COUNT(*) FROM commit_requests WHERE role_id = ?", (role_id,)
        ).fetchone()[0],
        "runs": len(runs),
    }
    new_source = str(Path(old["source_path"]).parent / new_id)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    if dry_run:
        return {
            "old_id": role_id,
            "new_id": new_id,
            "dry_run": True,
            "updated": updated,
            "event_id": None,
        }

    with conn:
        conn.execute("PRAGMA defer_foreign_keys = ON")
        conn.execute(
            """
            INSERT INTO roles (
                id, name, title, icon, role, identity, communication_style,
                principles, activation_prepend, activation_append,
                persistent_facts, source_path, updated_at, active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                new_id,
                old["name"],
                old["title"],
                old["icon"],
                old["role"],
                old["identity"],
                old["communication_style"],
                old["principles"],
                old["activation_prepend"],
                old["activation_append"],
                old["persistent_facts"],
                new_source,
                now,
            ),
        )
        conn.execute(
            "UPDATE role_menu SET role_id = ? WHERE role_id = ?",
            (new_id, role_id),
        )
        conn.execute(
            "UPDATE worklogs SET role_id = ? WHERE role_id = ?",
            (new_id, role_id),
        )
        conn.execute(
            "UPDATE commit_requests SET role_id = ? WHERE role_id = ?",
            (new_id, role_id),
        )
        for run_id, roles_list in runs:
            migrated = [new_id if entry == role_id else entry for entry in roles_list]
            conn.execute(
                "UPDATE workflow_runs SET roles = ? WHERE id = ?",
                (json.dumps(migrated, ensure_ascii=False), run_id),
            )
        conn.execute("DELETE FROM roles WHERE id = ?", (role_id,))
        cursor = conn.execute(
            """
            INSERT INTO role_events (event, old_id, new_id, at)
            VALUES ('id_rename', ?, ?, ?)
            """,
            (role_id, new_id, now),
        )

    return {
        "old_id": role_id,
        "new_id": new_id,
        "dry_run": False,
        "updated": updated,
        "event_id": cursor.lastrowid,
    }


def scan_roles(roles_dir: Path) -> tuple[dict, list[str], list[str]]:
    """Scan ``roles_dir`` for packages, keeping the first id on duplicates."""
    roles: dict[str, dict] = {}
    errors: list[str] = []
    warnings: list[str] = []

    capabilities = known_capabilities(roles_dir / CAPABILITIES_DIR_NAME)

    for package_dir in sorted(path for path in roles_dir.iterdir() if path.is_dir()):
        if package_dir.name.startswith("_"):
            continue
        data, package_errors, package_warnings = validate_package(
            package_dir, capabilities
        )
        errors.extend(package_errors)
        warnings.extend(package_warnings)
        if not data:
            continue
        role_id = data["id"]
        if role_id in roles:
            errors.append(
                f"{package_dir.name}: duplicate role id '{role_id}' "
                f"(already loaded from {Path(roles[role_id]['source_path']).name})"
            )
            continue
        roles[role_id] = data

    return roles, errors, warnings
