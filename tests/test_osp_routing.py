"""Native capability routing (C1–C7): scan table, static coverage, init integration."""

import json
from pathlib import Path

from scripts import osp_capabilities, osp_init

REPO = Path(__file__).resolve().parents[1]

DOMAIN_SKILLS = {
    "osp-deep-recon": "skills/osp-problem-definition/references/osp-deep-recon.md",
    "osp-code-review": "skills/osp-code-review/SKILL.md",
    "osp-qa-generate-e2e-tests": "skills/osp-tdd/references/osp-qa-generate-e2e-tests.md",
    "osp-architecture-design": "skills/osp-architecture/references/osp-architecture-design.md",
    "osp-codebase-design": "skills/osp-codebase-design/SKILL.md",
    "osp-domain-modeling": "skills/osp-codebase-design/references/osp-domain-modeling.md",
    "osp-prototype": "skills/osp-codebase-design/references/osp-prototype.md",
    "osp-implement-spec": "skills/osp-build/references/osp-implement-spec.md",
    "osp-tdd": "skills/osp-tdd/SKILL.md",
    "osp-wizard": "skills/osp-wizard/SKILL.md",
    "osp-feature": "skills/osp-feature/SKILL.md",
    "osp-bug": "skills/osp-bug/SKILL.md",
    "osp-refactor": "skills/osp-refactor/SKILL.md",
    "osp-experiment": "skills/osp-experiment/SKILL.md",
    "osp-architecture": "skills/osp-architecture/SKILL.md",
    "osp-algorithm": "skills/osp-algorithm/SKILL.md",
    "osp-architecture-scan": "skills/osp-architecture/references/osp-architecture-scan.md",
    "osp-baseline": "skills/osp-integrated-acceptance/references/osp-baseline.md",
    "osp-doc-review": "skills/osp-doc-review/references/osp-doc-review.md",
    "osp-trd": "skills/osp-trd/references/osp-trd.md",
    "osp-sad": "skills/osp-sad/references/osp-sad.md",
    "osp-adr": "skills/osp-adr/references/osp-adr.md",
    "osp-spec": "skills/osp-spec/references/osp-spec.md",
    "osp-bug-framing": "skills/osp-bug/references/osp-bug-framing.md",
    "osp-decompose": "skills/osp-decompose/SKILL.md",
    "osp-propagate": "skills/osp-propagate/references/osp-propagate.md",
    "osp-integrated-acceptance": "skills/osp-integrated-acceptance/SKILL.md",
    "osp-receive-review": "skills/osp-code-review/references/osp-receive-review.md",
    "osp-pr": "skills/osp-pr/SKILL.md",
    "osp-prd": "skills/osp-prd/SKILL.md",
    "osp-brainstorming": "skills/osp-problem-definition/references/osp-brainstorming.md",
}


def _skill(path, name, description):
    path.mkdir(parents=True, exist_ok=True)
    (path / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: '{description}'\n---\n\n# {name}\n",
        encoding="utf-8",
    )


def fixture(tmp_path):
    """Minimal project + home tree covering every scan source."""
    root = tmp_path / "project"
    home = tmp_path / "home"

    # A project OSP skill that mentions Zotero: it stays in the project count
    # and is not listed as an installed user skill.
    _skill(root / ".trae" / "skills" / "foo", "foo", "zotero bibliography helper")
    _skill(root / ".agents" / "skills" / "bar", "bar", "bar helper")
    _skill(
        home / ".trae-cn" / "skills" / "zotero",
        "zotero",
        "Zotero library, BibTeX citation export",
    )
    _skill(
        home / ".trae-cn" / "skills" / "agent-browser",
        "agent-browser",
        "browser automation",
    )
    _skill(
        home / ".trae-cn" / "builtin_skills" / "TRAE-code-review",
        "TRAE-code-review",
        "Native code review over the repository",
    )

    demo = home / ".trae-cn" / "plugins" / "local" / "demo" / "1.0.0"
    _skill(demo / "skills" / "demo", "demo", "demo skill")
    (demo / ".trae-plugin").mkdir(parents=True, exist_ok=True)
    (demo / ".trae-plugin" / "plugin.json").write_text(
        json.dumps(
            {
                "name": "demo",
                "version": "1.0.0",
                "mcpServers": {"demo-mcp": {"command": "demo"}},
            }
        ),
        encoding="utf-8",
    )

    nvidia = (
        home / ".trae-cn" / "plugins" / "trae-remote-official" / "nvidia" / "1.0.0"
    )
    _skill(nvidia / "skills" / "aiq-deploy", "aiq-deploy", "NVIDIA AI-Q deploy")
    (nvidia / ".trae-plugin").mkdir(parents=True, exist_ok=True)
    (nvidia / ".trae-plugin" / "plugin.json").write_text(
        json.dumps({"name": "nvidia", "version": "1.0.0"}),
        encoding="utf-8",
    )

    (home / ".trae-cn" / "installed-plugins.json").write_text(
        json.dumps(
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
                                    "source": {"path": str(demo)},
                                },
                                {
                                    "plugin_id": "trae-remote-official:nvidia",
                                    "name": "trae-remote-official:nvidia",
                                    "origin_plugin_name": "nvidia",
                                    "display_name": "nvidia",
                                    "version": "1.0.0",
                                    "source": {"path": str(nvidia)},
                                },
                            ]
                        }
                    ]
                }
            }
        ),
        encoding="utf-8",
    )
    (home / ".trae-cn" / "plugin-config.json").write_text(
        json.dumps(
            {
                "plugins": {
                    "local:demo": {"user_enabled": True},
                    "trae-remote-official:nvidia": {"user_enabled": True},
                }
            }
        ),
        encoding="utf-8",
    )

    mcp = home / ".trae-cn" / "mcps" / "s_project" / "demo" / "mcp_demo"
    mcp.mkdir(parents=True, exist_ok=True)
    (mcp / "SERVER_METADATA.json").write_text(
        json.dumps({"server_name": "mcp_demo"}), encoding="utf-8"
    )
    (mcp / "tools").mkdir(exist_ok=True)
    (mcp / "tools" / "one.json").write_text("{}", encoding="utf-8")

    appdata = tmp_path / "appdata"
    user_mcp = appdata / "Trae CN" / "User" / "mcp.json"
    user_mcp.parent.mkdir(parents=True, exist_ok=True)
    user_mcp.write_text(
        json.dumps(
            {
                "mcpServers": {
                    "unreal-mcp": {"url": "http://127.0.0.1:9999"},
                    "WolframLanguage": {"command": "wolfram"},
                    "hermes-agent": {"command": "hermes"},
                    "blender": {"command": "blender"},
                }
            }
        ),
        encoding="utf-8",
    )

    return root, home, appdata


def _frontmatter(text):
    lines = text.splitlines()
    assert lines[0].strip() == "---"
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip("'")
    return fields


def test_write_renders_inventory_counts_and_tables(tmp_path):
    root, home, appdata = fixture(tmp_path)
    path = osp_capabilities.write(root, home, appdata=appdata)

    assert path == root / ".osp" / "capabilities.md"
    text = path.read_text(encoding="utf-8")

    assert "Honest boundary" in text
    assert "## Agents" in text
    assert "| Trae / Trae CN |" in text
    assert "### Trae / Trae CN" in text
    assert "`demo` 1.0.0" in text
    assert "`nvidia` 1.0.0" in text
    assert "`mcp_demo` (1 tools)" in text
    assert "`unreal-mcp` (0 tools)" in text
    assert "`zotero`" not in text  # skills are count-only in the compact file

    for marker in (
        "Capability domains",
        "Missing domains",
        "Optional capabilities",
    ):
        assert marker not in text

    assert "- project skill files (nested included): 2" in text
    assert "- agents: 1" in text
    assert "- installed skills (per-agent sum): 5" in text
    assert "- plugins: 2 (enabled: 2" in text
    assert "- MCP servers: 6" in text


def test_disabled_plugin_contributes_no_advertised_capabilities(tmp_path):
    root, home, appdata = fixture(tmp_path)
    config_path = home / ".trae-cn" / "plugin-config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["plugins"]["trae-remote-official:nvidia"]["user_enabled"] = False
    config_path.write_text(json.dumps(config), encoding="utf-8")
    installed_path = home / ".trae-cn" / "installed-plugins.json"
    installed = json.loads(installed_path.read_text(encoding="utf-8"))
    nvidia = installed["data"]["marketplaces"][0]["plugins"][1]
    nvidia["origin_plugin_name"] = "aiq-research"
    nvidia["display_name"] = "aiq-research"
    installed_path.write_text(json.dumps(installed), encoding="utf-8")
    manifest_path = (
        home / ".trae-cn" / "plugins" / "trae-remote-official" / "nvidia"
        / "1.0.0" / ".trae-plugin" / "plugin.json"
    )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["name"] = "aiq-research"
    manifest["mcpServers"] = {"disabled-nvidia-mcp": {"command": "disabled"}}
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    data = osp_capabilities.scan(root, home, appdata)
    server_names = [server["name"] for server in data["mcp_servers"]]
    trae_skills = [skill["name"] for skill in data["agents"]["trae"]["skills"]]

    assert "aiq-deploy" not in trae_skills
    assert "demo" in trae_skills
    assert "disabled-nvidia-mcp" not in server_names
    assert "demo-mcp" in server_names


def test_domain_skills_have_no_handoff_sections():
    for name, rel in DOMAIN_SKILLS.items():
        text = (REPO / rel).read_text(encoding="utf-8")
        assert "## Handoff" not in text, name
        assert "## Stage handoff" not in text, name


def test_workflow_type_count_is_seven():
    for path in sorted((REPO / "skills").glob("osp-*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        assert "five type workflows" not in text, path
        assert "six type workflows" not in text, path
    for name in ("osp-feature", "osp-bug"):
        text = (REPO / "skills" / name / "references" / f"{name}.md").read_text(encoding="utf-8")
        assert "seven type workflows" in text, name


def test_workflow_routes_capabilities_before_dispatch():
    text = (REPO / "skills" / "osp-workflow" / "protocol.md").read_text(
        encoding="utf-8"
    )
    assert "Capability routing" in text
    assert "BLOCKED: missing" in text
    assert ".osp/capabilities.md" in text


def test_each_route_names_its_own_workflow_as_loader():
    routes = sorted((REPO / "skills").glob("osp-*/routes/*.md"))
    assert routes
    for route in routes:
        text = " ".join(route.read_text(encoding="utf-8").split())
        workflow = route.parents[1].name
        assert f"loaded by `{workflow}`" in text, route
        assert "loaded by `osp-workflow`" not in text, route


def test_all_roles_carry_preflight_and_routing_gap():
    role_files = sorted((REPO / "roles").glob("*/SKILL.md"))
    # K79 merged osp-architect; K92 merged r-analyst into pm; K106 removed
    # b-analyst, ux-designer, and the retired dev package.
    assert len(role_files) == 8
    for path in role_files:
        text = path.read_text(encoding="utf-8")
        assert "## Preflight (required)" in text, path
        assert "ROUTING_GAP" in text, path
        assert "BLOCKED: missing" in text, path
        assert text.index("## Preflight (required)") < text.index("## On Activation")


def test_init_and_evals_document_the_routing_layer():
    init_text = (REPO / "scripts" / "osp_init.py").read_text(encoding="utf-8")
    assert "osp_capabilities" in init_text

    evals = (REPO / "evals" / "README.md").read_text(encoding="utf-8")
    assert "Layer 2b" in evals
    assert "external-tool adoption" in evals


def test_init_writes_capability_table(tmp_path, monkeypatch):
    root, home, appdata = fixture(tmp_path)
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(root))
    monkeypatch.setenv("APPDATA", str(appdata))
    monkeypatch.setattr(Path, "home", lambda: home)

    osp_init.main()

    table = root / ".osp" / "capabilities.md"
    assert table.is_file()
    text = table.read_text(encoding="utf-8")
    assert "## Agents" in text
    assert "`unreal-mcp` (0 tools)" in text
