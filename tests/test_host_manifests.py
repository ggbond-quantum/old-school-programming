"""K76 — host manifest matrix golden tests."""

import json
import re
from pathlib import Path

from scripts.version import VERSION

ROOT = Path(__file__).resolve().parents[1]
NAME = "old-school-programming"

JSON_MANIFESTS = (
    ROOT / "plugin.json",
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".codex-plugin" / "plugin.json",
    ROOT / ".cursor-plugin" / "plugin.json",
    ROOT / ".kimi-plugin" / "plugin.json",
    ROOT / ".factory-plugin" / "plugin.json",
    ROOT / ".trae-plugin" / "plugin.json",
    ROOT / "gemini-extension.json",
    ROOT / "qwen-extension.json",
)


def test_json_manifests_share_name_version_and_skills():
    for path in JSON_MANIFESTS:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["name"] == NAME, path
        assert data["version"] == VERSION, path
        if "skills" in data:
            assert data["skills"] == "./skills/", path


def test_agent_plugins_root_manifest_declares_the_schema():
    data = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert "agent-plugins.org" in data["$schema"]
    assert data["skills"] == "./skills/"


def test_marketplaces_point_to_the_repo():
    claude = json.loads(
        (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert claude["plugins"][0]["name"] == NAME
    assert claude["plugins"][0]["version"] == VERSION
    assert claude["plugins"][0]["source"] == "./"

    codex = json.loads(
        (ROOT / ".agents" / "plugins" / "marketplace.json").read_text(
            encoding="utf-8"))
    assert codex["plugins"][0]["name"] == NAME
    assert codex["plugins"][0]["source"]["url"] == "./"

    codebuddy = json.loads(
        (ROOT / ".codebuddy-plugin" / "marketplace.json").read_text(
            encoding="utf-8"))
    assert codebuddy["plugins"][0]["name"] == NAME
    assert codebuddy["plugins"][0]["version"] == VERSION
    assert codebuddy["plugins"][0]["source"] == "./"


def test_hermes_manifest_carries_name_and_version():
    text = (ROOT / ".hermes-plugin" / "plugin.yaml").read_text(encoding="utf-8")
    assert re.search(
        rf"^name:\s*['\"]?{re.escape(NAME)}['\"]?\s*$", text, re.MULTILINE)
    assert re.search(
        rf"^version:\s*['\"]?{re.escape(VERSION)}['\"]?\s*$", text, re.MULTILINE)


def test_readme_matrix_lists_every_host():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for host in ("Claude Code", "CodeBuddy", "Codex", "Cursor", "Copilot",
                 "Factory", "Gemini", "Qwen", "Kimi", "Hermes", "OpenCode",
                 "DeepSeek Harness", "Trae"):
        assert host in text, host


def test_opencode_install_doc_exists():
    text = (ROOT / ".opencode" / "INSTALL.md").read_text(encoding="utf-8")
    assert "OSP_ROOT" in text
    assert "skills" in text


def test_dsh_install_doc_exists():
    text = (ROOT / ".dsh" / "INSTALL.md").read_text(encoding="utf-8")
    assert ".agents/skills" in text
    assert "OSP_ROOT" in text
    assert "dsh plugin" in text
