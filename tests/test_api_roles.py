"""HTTP API tests for roles, health, and sync (Slice C)."""

import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "roles"


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=ROLES)
    with TestClient(app) as test_client:
        yield test_client


def test_health_reports_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["db"].endswith("roles.db")


def test_list_returns_all_roles(client):
    response = client.get("/api/roles")

    assert response.status_code == 200
    roles = response.json()
    assert len(roles) == 10
    ids = {role["id"] for role in roles}
    assert "architect" in ids
    assert all(isinstance(role["menu_count"], int) for role in roles)


def test_detail_returns_profile_and_menu(client):
    response = client.get("/api/roles/architect")

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Winston"
    assert body["icon"] == "🏗️"
    assert [item["code"] for item in body["menu"]] == ["CA", "IR"]
    assert body["menu"][0]["skill"] == "osp-architecture"


def test_unknown_role_returns_404(client):
    response = client.get("/api/roles/does-not-exist")

    assert response.status_code == 404


def test_second_sync_reports_no_changes(client):
    response = client.post("/api/roles/sync")

    assert response.status_code == 200
    body = response.json()
    assert body["added"] == 0
    assert body["updated"] == 0
    assert body["errors"] == []


def test_sync_isolates_an_invalid_package(tmp_path):
    roles_copy = tmp_path / "roles"
    shutil.copytree(ROLES, roles_copy)
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=roles_copy)

    with TestClient(app) as client:
        assert client.get("/api/roles").json()[0]["id"]

        broken = roles_copy / "pm" / "role.toml"
        broken.write_text(
            broken.read_text(encoding="utf-8").replace('title = "Product Manager"\n', ""),
            encoding="utf-8",
        )

        report = client.post("/api/roles/sync").json()
        assert report["errors"], report
        assert report["warnings"] == []

        roles = client.get("/api/roles").json()
        assert len(roles) == 10
        assert client.get("/api/roles/pm").json()["title"] == "Product Manager"


def test_sync_rejects_duplicate_menu_codes_without_changing_role(tmp_path):
    roles_copy = tmp_path / "roles"
    shutil.copytree(ROLES, roles_copy)
    app = create_app(db_path=tmp_path / "roles.db", roles_dir=roles_copy)

    with TestClient(app) as client:
        before = client.get("/api/roles/architect").json()
        package = roles_copy / "architect" / "role.toml"
        package.write_text(
            package.read_text(encoding="utf-8")
            + '\n[[menu]]\ncode = "CA"\ndescription = "Duplicate"\nprompt = "Again"\n',
            encoding="utf-8",
        )

        response = client.post("/api/roles/sync")

        assert response.status_code == 200, response.text
        assert any(
            "duplicate menu code 'CA'" in error
            for error in response.json()["errors"]
        )
        assert client.get("/api/roles/architect").json() == before


def test_machine_sync_reconciles_only_the_changed_role_source(tmp_path):
    runtime = tmp_path / "runtime"
    project_root = tmp_path / "alpha"
    project_root.mkdir()
    for role_id in ("dev", "pm"):
        shutil.copytree(ROLES / role_id, runtime / "roles" / role_id)
    shutil.copytree(ROLES / "dev", project_root / "roles" / "dev")
    project_package = project_root / "roles" / "dev" / "role.toml"
    project_package.write_text(
        project_package.read_text(encoding="utf-8").replace(
            'name = "Amelia"', 'name = "Project Dev"'
        ),
        encoding="utf-8",
    )
    app = create_app(runtime_dir=runtime)

    with TestClient(app) as client:
        entry = client.post("/api/projects", json={"root": str(project_root)}).json()
        roles_url = f"/api/roles?project={entry['id']}"
        sync_url = f"/api/roles/sync?project={entry['id']}"

        def indexed_roles():
            return {
                role["id"]: role["name"] for role in client.get(roles_url).json()
            }

        assert indexed_roles() == {"dev": "Project Dev", "pm": "John"}
        assert client.post(sync_url).status_code == 200
        assert indexed_roles() == {"dev": "Project Dev", "pm": "John"}

        shutil.rmtree(project_root / "roles" / "dev")
        assert client.post(sync_url).status_code == 200
        assert indexed_roles() == {"dev": "Amelia", "pm": "John"}

        shutil.rmtree(runtime / "roles" / "pm")
        assert client.post(sync_url).status_code == 200
        assert indexed_roles() == {"dev": "Amelia"}
