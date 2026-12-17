"""Capability inventory — per-agent lists, compact/full caps, prose fields."""

import json
from pathlib import Path

from scripts import osp_capabilities

REPO = Path(__file__).resolve().parents[1]


def _agent(label, skills=(), plugins=(), mcps=()):
    return {
        "label": label,
        "home": "~/.agent",
        "present": True,
        "skills": [
            {"name": name, "description": "skill description"} for name in skills
        ],
        "plugins": [
            {
                "name": name,
                "version": "1.0.0",
                "enabled": "unknown",
                "description": "plugin description",
            }
            for name in plugins
        ],
        "mcps": [
            {"name": name, "tools": 3, "description": "mcp description"}
            for name in mcps
        ],
    }


def _data(agents):
    return {
        "project_skills": [{"name": "project-skill"}],
        "agents": agents,
        "plugins": [
            plugin for info in agents.values() for plugin in info["plugins"]
        ],
        "mcp_servers": [
            mcp for info in agents.values() for mcp in info["mcps"]
        ],
        "clis": [{"name": "git", "path": "git"}],
        "warnings": [],
    }


def test_compact_lists_agent_counts_mcps_and_top_plugins():
    agents = {
        "trae": _agent(
            "Trae / Trae CN",
            skills=[f"skill-{index}" for index in range(30)],
            plugins=[f"plugin-{index}" for index in range(25)],
            mcps=["serena"],
        )
    }
    text = osp_capabilities.render(_data(agents), Path("."), Path("."))

    assert "## Agents" in text
    assert "| Trae / Trae CN |" in text
    assert "### Trae / Trae CN" in text
    assert any(
        "Skills:" in line and "30" in line for line in text.splitlines()
    )
    assert "serena" in text
    assert "3 tools" in text
    assert "mcp description" in text
    assert "`plugin-0`" in text
    assert "1.0.0" in text
    assert "plugin description" in text
    assert "`plugin-19`" in text
    assert "`plugin-24`" not in text
    assert "5 more" in text
    assert "--find" in text


def test_full_json_lists_every_skill_plugin_and_mcp():
    agents = {
        "trae": _agent(
            "Trae / Trae CN",
            skills=[f"skill-{index}" for index in range(30)],
            plugins=[f"plugin-{index}" for index in range(25)],
            mcps=["serena"],
        )
    }
    payload = json.loads(osp_capabilities.render_full(_data(agents)))

    assert set(payload) == {"trae"}
    trae = payload["trae"]
    assert set(trae) == {"skills", "plugins", "mcps"}
    assert len(trae["skills"]) == 30
    assert trae["skills"]["skill-29"] == "skill description"
    assert trae["plugins"]["plugin-24"] == "plugin description"
    assert trae["mcps"] == {"serena": "mcp description"}


def test_write_full_creates_json_not_markdown(tmp_path):
    agents = {
        "trae": _agent(
            "Trae / Trae CN", skills=["s"], plugins=["p"], mcps=["m"]
        )
    }
    root = tmp_path / "project"
    root.mkdir()
    home = tmp_path / "home"
    home.mkdir()

    osp_capabilities.write(root, home, result=_data(agents), full=True)

    compact = root / ".osp" / "capabilities.md"
    full = root / ".osp" / "capabilities-full.json"
    assert compact.is_file()
    assert full.is_file()
    assert not (root / ".osp" / "capabilities-full.md").exists()
    assert json.loads(full.read_text(encoding="utf-8"))["trae"]["skills"] == {
        "s": "skill description"
    }


def test_scan_emits_inventory_without_domain_keys(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    home = tmp_path / "home"
    home.mkdir()

    data = osp_capabilities.scan(
        root, home, appdata=tmp_path / "appdata", agents="trae"
    )

    assert set(data) == {
        "project_skills",
        "agents",
        "plugins",
        "mcp_servers",
        "clis",
        "warnings",
    }
    assert data["agents"]["trae"]["skills"] == []
    assert data["agents"]["trae"]["present"] is False


def test_query_inventory_filters_by_text_agent_and_kind():
    inventory = {
        "trae": {
            "skills": {
                "zotero": "Zotero bibliography",
                "browser": "Page automation",
            },
            "plugins": {"demo": "Demo plugin"},
            "mcps": {"blender": "3D tool"},
        },
        "claude": {
            "skills": {"research": "Deep research"},
            "plugins": {},
            "mcps": {},
        },
    }

    assert [
        match["name"]
        for match in osp_capabilities.query_inventory(inventory, "zotero")
    ] == ["zotero"]
    assert [
        match["name"]
        for match in osp_capabilities.query_inventory(
            inventory, None, agent="claude")
    ] == ["research"]
    assert [
        match["name"]
        for match in osp_capabilities.query_inventory(inventory, None, kind="mcps")
    ] == ["blender"]
    assert osp_capabilities.query_inventory(inventory, "missing") == []


def test_query_cli_reads_full_json_without_scanning(
    tmp_path, monkeypatch, capsys
):
    root = tmp_path
    osp = root / ".osp"
    osp.mkdir()
    (osp / "capabilities-full.json").write_text(
        json.dumps({
            "trae": {
                "skills": {
                    "zotero": "Zotero bibliography",
                    "browser": "Page automation",
                },
                "plugins": {"demo": "Demo plugin"},
                "mcps": {"blender": "3D tool"},
            }
        }),
        encoding="utf-8",
    )
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(root))

    code = osp_capabilities.main(["--find", "zotero"])
    output = capsys.readouterr().out

    assert code == 0
    assert "Capability matches: 1" in output
    assert "trae/skills" in output
    assert "`zotero`" in output
    assert "Zotero bibliography" in output
    assert "demo" not in output

    code = osp_capabilities.main([
        "--agent", "trae", "--kind", "skills", "--limit", "1"
    ])
    output = capsys.readouterr().out

    assert code == 0
    assert "Capability matches: 2" in output
    assert "showing 1 of 2" in output


def test_query_cli_without_full_file_degrades(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(tmp_path))

    code = osp_capabilities.main(["--find", "zotero"])
    output = capsys.readouterr().out

    assert code == 0
    assert "is missing; run with --full" in output


def test_capability_field_names_are_documented():
    triage = (REPO / "skills" / "osp-triage" / "SKILL.md").read_text(encoding="utf-8")
    assert "capability" in triage
    assert "tool" in triage
    assert "fallback" in triage
    assert "required" in triage
    assert "optional" in triage
    assert "name" in triage
    assert "description" in triage

    workflow = (REPO / "skills" / "osp-workflow" / "protocol.md").read_text(
        encoding="utf-8"
    )
    assert "fallback" in workflow
    assert "required" in workflow
    assert "optional" in workflow
    assert "name" in workflow
    assert "description" in workflow
