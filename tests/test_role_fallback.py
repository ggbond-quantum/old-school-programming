"""Role indexing fallback: runtime roles always, project roles override by id."""

from pathlib import Path

from fastapi.testclient import TestClient

from server.app import create_app

ROLE_TOML = """[role]
id = "{id}"
name = "{name}"
title = "Test Role"
icon = "T"
role = "Do {name} work."
identity = "Test identity."
communication_style = "Brief."
principles = []

[activation]
prepend = []
append = []
persistent_facts = []
"""


def write_role(root: Path, role_id: str, name: str) -> Path:
    """Write a minimal valid role package under ``root/roles/<id>``."""
    package = root / "roles" / role_id
    package.mkdir(parents=True, exist_ok=True)
    (package / "role.toml").write_text(
        ROLE_TOML.format(id=role_id, name=name), encoding="utf-8"
    )
    (package / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")
    return package


def test_project_without_roles_uses_the_runtime_roles(tmp_path):
    runtime = tmp_path / "runtime"
    write_role(runtime, "dev", "Runtime Dev")
    project_root = tmp_path / "alpha"
    project_root.mkdir()

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        entry = client.post("/api/projects", json={"root": str(project_root)}).json()

        roles = client.get(f"/api/roles?project={entry['id']}").json()
        assert [(role["id"], role["name"]) for role in roles] == [
            ("dev", "Runtime Dev")
        ]

        created = client.post(
            f"/api/worklogs?project={entry['id']}",
            json={"role_id": "dev", "summary": "runtime role work"},
        )
        assert created.status_code == 201, created.text

    assert (
        project_root / ".osp" / "roles" / "dev" / "worklog.jsonl"
    ).is_file()


def test_project_roles_override_runtime_roles_by_id(tmp_path):
    runtime = tmp_path / "runtime"
    write_role(runtime, "dev", "Runtime Dev")
    write_role(runtime, "helper", "Runtime Helper")
    project_root = tmp_path / "alpha"
    write_role(project_root, "dev", "Project Dev")

    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        entry = client.post("/api/projects", json={"root": str(project_root)}).json()

        roles = {
            role["id"]: role["name"]
            for role in client.get(f"/api/roles?project={entry['id']}").json()
        }
        assert roles == {"dev": "Project Dev", "helper": "Runtime Helper"}

        report = client.post(f"/api/roles/sync?project={entry['id']}").json()
        assert report["errors"] == []
        assert report["added"] == 0

        roles = {
            role["id"]: role["name"]
            for role in client.get(f"/api/roles?project={entry['id']}").json()
        }
        assert roles == {"dev": "Project Dev", "helper": "Runtime Helper"}
