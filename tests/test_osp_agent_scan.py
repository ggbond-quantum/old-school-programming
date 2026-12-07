"""Agent-aware capability scan — per-agent skills, plugins, and MCPs."""

import json
from pathlib import Path

from scripts import osp_capabilities


def _skill(base, name, description="capability"):
    base.mkdir(parents=True, exist_ok=True)
    (base / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: '{description}'\n---\n\n# {name}\n",
        encoding="utf-8",
    )


def _plugin(base, manifest_rel, name, version="1.0.0", description=""):
    manifest = base / manifest_rel
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(
        json.dumps(
            {
                "name": name,
                "version": version,
                "description": description,
                "mcpServers": {},
            }
        ),
        encoding="utf-8",
    )
    return manifest


def _json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def fixture(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    home = tmp_path / "home"
    appdata = tmp_path / "appdata"

    trae = home / ".trae-cn"
    _skill(trae / "skills" / "zotero", "zotero", "Zotero bibliography")
    trae_plugin = trae / "plugins" / "local" / "demo" / "1.0.0"
    _plugin(trae_plugin, ".trae-plugin/plugin.json", "demo", description="Trae demo")
    _skill(trae_plugin / "skills" / "demo", "demo", "Demo skill")
    mcp = trae / "mcps" / "s_project" / "demo" / "mcp_demo"
    mcp.mkdir(parents=True)
    (mcp / "SERVER_METADATA.json").write_text(
        json.dumps({"server_name": "mcp_demo", "description": "Trae MCP"}),
        encoding="utf-8",
    )
    (mcp / "tools").mkdir()
    (mcp / "tools" / "one.json").write_text("{}", encoding="utf-8")
    _json(
        trae / "installed-plugins.json",
        {
            "data": {
                "marketplaces": [
                    {
                        "plugins": [
                            {
                                "plugin_id": "local:demo",
                                "name": "local:demo",
                                "origin_plugin_name": "demo",
                                "display_name": "demo",
                                "version": "1.0.0",
                                "source": {"path": str(trae_plugin)},
                            }
                        ]
                    }
                ]
            }
        },
    )
    _json(
        trae / "plugin-config.json",
        {"plugins": {"local:demo": {"user_enabled": True}}},
    )

    claude = home / ".claude"
    _skill(claude / "skills" / "claude-skill", "claude-skill", "Claude skill")
    _plugin(
        claude / "plugins" / "cache" / "vendor" / "claude-tool" / "1.0.0",
        ".claude-plugin/plugin.json",
        "claude-tool",
        description="Claude plugin",
    )
    _json(
        claude / "settings.json",
        {
            "mcpServers": {
                "zotero-mcp": {"command": "zotero-mcp", "description": "Claude MCP"}
            }
        },
    )

    qwen = home / ".qwen"
    _plugin(
        qwen / "plugins" / "qwen-tool" / "1.0.0",
        "plugin.json",
        "qwen-tool",
        description="Qwen plugin",
    )
    _json(
        qwen / "settings.json",
        {"mcpServers": {"browser-mcp": {"command": "browser-mcp"}}},
    )

    return root, home, appdata


def test_detect_agents_auto_and_override(tmp_path):
    _root, home, _appdata = fixture(tmp_path)
    assert osp_capabilities.detect_agents(home, "auto") == [
        "trae",
        "claude",
        "qwen",
    ]
    assert osp_capabilities.detect_agents(home, "trae,claude") == ["trae", "claude"]
    assert set(osp_capabilities.detect_agents(home, "all")) == set(
        osp_capabilities.HOSTS
    )


def test_scan_reads_each_agent_skills_plugins_and_mcps(tmp_path):
    root, home, appdata = fixture(tmp_path)
    data = osp_capabilities.scan(root, home, appdata, agents="auto")

    assert set(data["agents"]) == {"trae", "claude", "qwen"}

    trae = data["agents"]["trae"]
    assert any(skill["name"] == "zotero" for skill in trae["skills"])
    assert any(plugin["name"] == "demo" for plugin in trae["plugins"])
    assert any(server["name"] == "mcp_demo" for server in trae["mcps"])

    claude = data["agents"]["claude"]
    assert any(skill["name"] == "claude-skill" for skill in claude["skills"])
    assert any(plugin["name"] == "claude-tool" for plugin in claude["plugins"])
    assert any(server["name"] == "zotero-mcp" for server in claude["mcps"])

    qwen = data["agents"]["qwen"]
    assert any(plugin["name"] == "qwen-tool" for plugin in qwen["plugins"])
    assert any(server["name"] == "browser-mcp" for server in qwen["mcps"])

    assert "domains" not in data
    assert "missing" not in data


def test_render_has_per_agent_sections(tmp_path):
    root, home, appdata = fixture(tmp_path)
    data = osp_capabilities.scan(root, home, appdata, agents="auto")
    text = osp_capabilities.render(data, root, home)

    assert "## Agents" in text
    assert "### Trae / Trae CN" in text
    assert "### Claude Code" in text
    assert "### Qwen Code" in text
    assert "`zotero-mcp`" in text
    assert "`browser-mcp`" in text
    assert "`demo`" in text
    assert "`qwen-tool`" in text
    assert "## Capability domains" not in text
    assert "## Missing domains" not in text

    full = json.loads(osp_capabilities.render_full(data))
    assert "claude-skill" in full["claude"]["skills"]
    assert "qwen-tool" in full["qwen"]["plugins"]
