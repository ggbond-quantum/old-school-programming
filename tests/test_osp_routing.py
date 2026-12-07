"""Native capability routing (C1–C7): scan table, static coverage, init integration."""

import json
from pathlib import Path

from scripts import osp_capabilities, osp_init

REPO = Path(__file__).resolve().parents[1]

DOMAIN_SKILLS = (
    "osp-deep-recon",
    "osp-code-review",
    "osp-ux",
    "osp-qa-generate-e2e-tests",
    "osp-architecture-design",
    "osp-codebase-design",
    "osp-domain-modeling",
    "osp-prototype",
    "osp-implement-spec",
    "osp-tdd",
    "osp-wizard",
    "osp-feature",
    "osp-bug",
    "osp-refactor",
    "osp-experiment",
    "osp-architecture",
    "osp-algorithm",
    "osp-architecture-scan",
    "osp-baseline",
    "osp-doc-review",
    "osp-bug-framing",
    "osp-decompose",
    "osp-propagate",
    "osp-integrated-acceptance",
    "osp-receive-review",
    "osp-pr",
    "osp-prd",
    "osp-product-brief",
    "osp-brainstorming",
)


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

    # A project OSP skill that mentions Zotero: it must stay in counts and
    # never appear as a domain handoff source.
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


def test_write_renders_domains_counts_and_tables(tmp_path):
    root, home, appdata = fixture(tmp_path)
    path = osp_capabilities.write(root, home, appdata=appdata)

    assert path == root / ".osp" / "capabilities.md"
    text = path.read_text(encoding="utf-8")

    assert "Honest boundary" in text
    assert "Scan scope" in text
    for domain in osp_capabilities.DOMAINS:
        assert f"| `{domain}` |" in text, domain

    domains = text.split("## Capability domains", 1)[1].split("## Counts", 1)[0]
    assert "| `references` | Available | Primary: skill:zotero (user)" in domains
    assert "| `nvidia` | Available | Primary: skill:aiq-deploy (plugin)" in domains
    assert "| `browser` | Available | Primary: skill:agent-browser (user)" in domains
    # Project OSP skills are process, never a handoff source.
    assert "(project)" not in domains

    # Availability needs a domain-specific external source, not a generic match.
    assert "| `code_intelligence` | - | - |" in domains
    assert "| `media` | - | - |" in domains

    missing = text.split("## Missing domains", 1)[1]
    assert "- `media` —" in missing
    assert "- `code_intelligence` —" in missing

    assert "- project skill files (nested included): 2" in text
    assert "- user skill files (nested included): 2" in text
    assert "- builtin skill files (nested included): 1" in text
    assert "- plugin skill files (nested included): 2" in text
    assert "- plugins: 2 (enabled: 2" in text
    assert "- MCP servers: 6" in text

    assert "| `local:demo` | 1.0.0 | enabled | 1 |" in text
    assert "| `mcp_demo` | 1 |" in text
    assert "| `unreal-mcp` | 0 | trae user config |" in text

    covered = sum(1 for d in osp_capabilities.DOMAINS if f"| `{d}` |" in text)
    print(f"routing coverage: {covered}/{len(osp_capabilities.DOMAINS)} domains")
    assert covered == len(osp_capabilities.DOMAINS) == 12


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

    assert (
        [skill["name"] for skill in data["plugin_skills"]],
        "disabled-nvidia-mcp" in server_names,
        data["domains"]["nvidia"],
        "demo-mcp" in server_names,
    ) == (["demo"], False, [], True)


def test_domain_skills_have_no_handoff_sections():
    for name in DOMAIN_SKILLS:
        text = (REPO / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "## Handoff" not in text, name
        assert "## Stage handoff" not in text, name
        assert "Not for" in _frontmatter(text)["description"], name


def test_workflow_type_count_is_seven():
    for path in sorted((REPO / "skills").glob("osp-*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        assert "five type workflows" not in text, path
        assert "six type workflows" not in text, path
    for name in ("osp-feature", "osp-bug"):
        text = (REPO / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "seven type workflows" in text, name


def test_workflow_routes_capabilities_before_dispatch():
    text = (REPO / "skills" / "osp-workflow" / "SKILL.md").read_text(encoding="utf-8")
    assert "Capability routing" in text
    assert "BLOCKED: missing" in text
    assert ".osp/capabilities.md" in text


def test_all_roles_carry_preflight_and_routing_gap():
    role_files = sorted((REPO / "roles").glob("*/SKILL.md"))
    assert len(role_files) == 12  # 11 before K82 added ui-designer; K79 merged osp-architect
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
    assert "| `references` |" in text
    assert "| `unreal-mcp` |" in text
