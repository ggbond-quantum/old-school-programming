"""Role lifecycle: display renames, new roles, and log inheritance (M7 era)."""

import json
import shutil
from pathlib import Path

from fastapi.testclient import TestClient

from server.app import create_app

ROLE_TOML = """[role]
id = "{role_id}"
name = "{name}"
title = "{title}"
icon = "🏗️"
role = "System architect"
identity = "Keeps invariants explicit."
communication_style = "Direct."
principles = ["Evidence over claims"]

[activation]
prepend = []
append = []
persistent_facts = []

[[menu]]
code = "CA"
description = "Check architecture"
prompt = "Review the architecture invariants."
"""

SKILL_MD = """# Role

This package lives in `roles/{role_id}/`; shared skills live in `skills/osp-*/`.

Load the bundle with `node scripts/roleloader.mjs load {role_id} --json`.
"""


def write_package(roles_dir: Path, role_id: str, name: str, title: str = "Architect") -> None:
    package = roles_dir / role_id
    package.mkdir(parents=True)
    (package / "role.toml").write_text(
        ROLE_TOML.format(role_id=role_id, name=name, title=title),
        encoding="utf-8",
    )
    (package / "SKILL.md").write_text(
        SKILL_MD.format(role_id=role_id), encoding="utf-8"
    )


def test_display_rename_keeps_worklogs_and_current_name(tmp_path):
    roles_dir = tmp_path / "roles"
    write_package(roles_dir, "architect", "Winston")

    app = create_app(
        db_path=tmp_path / "roles.db", roles_dir=roles_dir, root=tmp_path
    )
    with TestClient(app) as client:
        logged = client.post(
            "/api/worklogs",
            json={
                "role_id": "architect",
                "summary": "Before the rename",
                "files": ["docs/trd/architecture.md"],
            },
        )
        assert logged.status_code == 201, logged.text

        role_file = roles_dir / "architect" / "role.toml"
        text = role_file.read_text(encoding="utf-8")
        role_file.write_text(
            text.replace('name = "Winston"', 'name = "Win"'), encoding="utf-8"
        )

        synced = client.post("/api/roles/sync").json()
        assert synced["errors"] == []
        assert synced["updated"] >= 1

        profile = client.get("/api/roles/architect").json()
        assert profile["name"] == "Win"

        bundle = client.get("/api/roles/architect/activation").json()
        assert bundle["profile"]["name"] == "Win"
        assert [log["summary"] for log in bundle["worklogs"]] == ["Before the rename"]

        history = client.get("/api/worklogs", params={"role_id": "architect"}).json()
        assert len(history) == 1
        assert history[0]["summary"] == "Before the rename"

        ledger = tmp_path / ".osp" / "roles" / "architect" / "worklog.jsonl"
        assert ledger.is_file()
        assert json.loads(ledger.read_text(encoding="utf-8").splitlines()[-1])[
            "summary"
        ] == "Before the rename"


def test_new_role_starts_empty_and_removal_keeps_logs(tmp_path):
    roles_dir = tmp_path / "roles"
    write_package(roles_dir, "architect", "Winston")
    write_package(roles_dir, "qa-lead", "Quinn", "QA Lead")

    app = create_app(
        db_path=tmp_path / "roles.db", roles_dir=roles_dir, root=tmp_path
    )
    with TestClient(app) as client:
        client.post("/api/roles/sync")

        roles = client.get("/api/roles").json()
        assert "qa-lead" in {role["id"] for role in roles}

        bundle = client.get("/api/roles/qa-lead/activation").json()
        assert bundle["worklogs"] == []

        logged = client.post(
            "/api/worklogs",
            json={"role_id": "qa-lead", "summary": "First QA review"},
        )
        assert logged.status_code == 201

        shutil.rmtree(roles_dir / "qa-lead")
        synced = client.post("/api/roles/sync").json()
        assert synced["errors"] == []

        active = {role["id"] for role in client.get("/api/roles").json()}
        assert "qa-lead" not in active
        assert client.get("/api/roles/qa-lead/activation").status_code == 404

        history = client.get("/api/worklogs", params={"role_id": "qa-lead"}).json()
        assert [log["summary"] for log in history] == ["First QA review"]
