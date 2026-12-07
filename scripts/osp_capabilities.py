#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:capabilities — installed agent capability inventory (L0).

Scans each detected agent's home for skills, plugins, and MCP servers, plus
project skills and common CLIs, then writes `.osp/capabilities.md`. Items are
listed by agent and kind with names and descriptions; the scan does not
classify them into domains. The agent matches a task to an item by name and
description. A `--find` query reads the full JSON and prints only bounded
matches, so the agent never loads the whole inventory.

Filesystem/config scan only: no network, no live session state. Remote
marketplace items that are not installed do not appear here. Every read or
parse failure degrades to a warning; the script always exits 0.
"""

import argparse
import json
import os
import shutil
import sys
import tomllib
from datetime import datetime
from pathlib import Path

CLI_NAMES = ("node", "python", "uv", "git", "gh", "glab", "docker", "npm", "pnpm")

# Agent-facing install roots. A host is detected when any of its ``homes``
# exists. The registry is data-driven so a new host can be added without
# touching the scan logic.
HOSTS = {
    "trae": {
        "label": "Trae / Trae CN",
        "homes": (".trae-cn", ".trae"),
        "skills": (".trae-cn/skills", ".trae/skills"),
        "plugins": (".trae-cn/plugins", ".trae/plugins"),
        "mcp_metadata": (".trae-cn/mcps", ".trae/mcps"),
        "mcp_configs": (".trae/mcp.json",),
    },
    "claude": {
        "label": "Claude Code",
        "homes": (".claude",),
        "skills": (".claude/skills",),
        "plugins": (".claude/plugins",),
        "mcp_configs": (".claude.json", ".claude/settings.json"),
    },
    "codex": {
        "label": "Codex CLI",
        "homes": (".codex",),
        "skills": (".codex/skills",),
        "plugins": (),
        "mcp_configs": (".codex/config.toml",),
    },
    "qwen": {
        "label": "Qwen Code",
        "homes": (".qwen",),
        "skills": (),
        "plugins": (".qwen/plugins",),
        "mcp_configs": (".qwen/settings.json",),
    },
    "codebuddy": {
        "label": "CodeBuddy",
        "homes": (".codebuddy",),
        "skills": (".codebuddy/skills-marketplace",),
        "plugins": (".codebuddy/plugins",),
        "mcp_configs": (".codebuddy/mcp.json", ".codebuddy/settings.json"),
    },
    "copilot": {
        "label": "GitHub Copilot",
        "homes": (".copilot",),
        "skills": (),
        "plugins": (),
        "mcp_configs": (".copilot/config.json",),
    },
    "opencode": {
        "label": "OpenCode",
        "homes": (".config/opencode",),
        "skills": (".config/opencode/skills",),
        "plugins": (".config/opencode/plugins",),
        "mcp_configs": (".config/opencode/opencode.json",),
    },
    "cursor": {
        "label": "Cursor",
        "homes": (".cursor",),
        "skills": (),
        "plugins": (),
        "mcp_configs": (".cursor/mcp.json", ".cursor/settings.json"),
    },
    "gemini": {
        "label": "Gemini CLI",
        "homes": (".gemini",),
        "skills": (),
        "plugins": (),
        "mcp_configs": (".gemini/settings.json",),
    },
    "kimi": {
        "label": "Kimi Code",
        "homes": (".kimi",),
        "skills": (),
        "plugins": (),
        "mcp_configs": (".kimi/settings.json", ".kimi/mcp.json"),
    },
    "hermes": {
        "label": "Hermes Agent",
        "homes": (".hermes",),
        "skills": (),
        "plugins": (".hermes/plugins",),
        "mcp_configs": (".hermes/config.json",),
    },
    "factory": {
        "label": "Factory Droid",
        "homes": (".factory",),
        "skills": (),
        "plugins": (),
        "mcp_configs": (".factory/mcp.json", ".factory/settings.json"),
    },
}


def detect_agents(home, agents="auto"):
    """Return the host ids to scan; ``auto`` detects existing home dirs."""
    home = Path(home)
    if agents == "all":
        return list(HOSTS)
    if agents and agents != "auto":
        if isinstance(agents, str):
            requested = [part.strip() for part in agents.split(",") if part.strip()]
        else:
            requested = [str(part).strip() for part in agents if str(part).strip()]
        unknown = [host for host in requested if host not in HOSTS]
        if unknown:
            raise ValueError(f"unknown agent(s): {', '.join(unknown)}")
        return requested
    found = [
        host for host, config in HOSTS.items()
        if any((home / rel).exists() for rel in config["homes"])
    ]
    return found or ["trae"]


def _warn(warnings, message):
    warnings.append(str(message))


def _load_json(path, warnings, label):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        _warn(warnings, f"{label}: {exc}")
        return None


def _read_skill(path):
    """Skill name + description from the small ``---`` block, folder name fallback."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return Path(path).parent.name, ""
    lines = text.splitlines()
    fields = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            key, _, value = line.partition(":")
            if key.strip() in ("name", "description"):
                fields[key.strip()] = value.strip().strip("'\"")
    return fields.get("name") or Path(path).parent.name, fields.get("description", "")


def _scan_skill_dir(base, source, warnings, only_skills=False):
    results = []
    base = Path(base)
    if not base.is_dir():
        return results
    try:
        for path in sorted(base.rglob("SKILL.md")):
            if only_skills and "skills" not in path.relative_to(base).parts:
                continue
            name, description = _read_skill(path)
            results.append({
                "name": name,
                "description": description,
                "source": source,
                "path": str(path),
            })
    except OSError as exc:
        _warn(warnings, f"skill scan failed for {base}: {exc}")
    return results


def _host_home(home, config):
    for rel in config["homes"]:
        path = home / rel
        if path.is_dir():
            return path
    return home / config["homes"][0]


def _scan_host_skills(home, host, config, warnings):
    results = []
    for rel in config.get("skills", ()):
        base = home / rel
        if base.is_dir():
            for skill in _scan_skill_dir(base, host, warnings):
                skill["host"] = host
                results.append(skill)
    return _dedupe_skills(results)


def _scan_host_plugin_skills(home, host, config, warnings):
    results = []
    for rel in config.get("plugins", ()):
        base = home / rel
        if base.is_dir():
            for skill in _scan_skill_dir(base, host, warnings, only_skills=True):
                skill["host"] = host
                results.append(skill)
    return _dedupe_skills(results)


def _find_plugin_manifests(base):
    found = []
    for pattern in (
        ".claude-plugin/plugin.json",
        ".trae-plugin/plugin.json",
        "plugin.json",
    ):
        try:
            for path in sorted(base.rglob(pattern)):
                if any(part in ("node_modules", ".git") for part in path.parts):
                    continue
                found.append(path)
        except OSError:
            continue
    return sorted(set(found), key=lambda path: str(path))


def _manifest_mcp_names(manifest):
    if not isinstance(manifest, dict):
        return []
    mcp = manifest.get("mcpServers")
    if isinstance(mcp, dict):
        return [str(name) for name in mcp]
    if isinstance(mcp, list):
        return [str(name) for name in mcp]
    return []


def _scan_host_plugins(home, host, config, warnings):
    results = []
    seen = set()
    for rel in config.get("plugins", ()):
        base = home / rel
        if not base.is_dir():
            continue
        for manifest_path in _find_plugin_manifests(base):
            data = _load_json(
                manifest_path, warnings, f"{host} plugin manifest {manifest_path}"
            )
            if not isinstance(data, dict):
                continue
            name = data.get("name")
            if not name:
                continue
            if manifest_path.parent.name.startswith("."):
                root = manifest_path.parent.parent
            else:
                root = manifest_path.parent
            key = (host, str(name))
            if key in seen:
                continue
            seen.add(key)
            results.append({
                "id": f"{host}:{name}",
                "name": str(name),
                "version": data.get("version") or "?",
                "enabled": "unknown",
                "description": data.get("description") or "",
                "mcp": _manifest_mcp_names(data),
                "path": str(root),
                "host": host,
            })
    return results


def _mcp_names_from_json(path, warnings):
    data = _load_json(path, warnings, f"MCP config {path}")
    if not isinstance(data, dict):
        return []
    spec = None
    for key in ("mcpServers", "servers", "mcp_servers"):
        if isinstance(data.get(key), dict):
            spec = data[key]
            break
    if spec is None and isinstance(data.get("mcp"), dict):
        mcp = data["mcp"]
        for key in ("servers", "mcpServers"):
            if isinstance(mcp.get(key), dict):
                spec = mcp[key]
                break
    if not isinstance(spec, dict):
        return []
    results = []
    for name, value in spec.items():
        description = value.get("description", "") if isinstance(value, dict) else ""
        results.append((str(name), description))
    return results


def _mcp_names_from_toml(path, warnings):
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        _warn(warnings, f"MCP config {path}: {exc}")
        return []
    spec = data.get("mcp_servers") if isinstance(data, dict) else None
    if not isinstance(spec, dict) and isinstance(data, dict):
        mcp = data.get("mcp")
        spec = mcp.get("servers") if isinstance(mcp, dict) else None
    if not isinstance(spec, dict):
        return []
    return [(str(name), "") for name in spec]


def _scan_host_mcps(home, host, config, warnings):
    results = []
    seen = set()
    for rel in config.get("mcp_configs", ()):
        path = home / rel
        if not path.is_file():
            continue
        names = (
            _mcp_names_from_toml(path, warnings)
            if path.suffix == ".toml"
            else _mcp_names_from_json(path, warnings)
        )
        for name, description in names:
            key = name.strip().lower().removeprefix("mcp_")
            if key in seen:
                continue
            seen.add(key)
            results.append({
                "name": name,
                "tools": 0,
                "sources": [f"{host} config"],
                "description": description,
                "host": host,
            })
    return results


def _merge_mcps(entries):
    merged = {}
    for entry in entries:
        key = str(entry.get("name", "")).strip().lower().removeprefix("mcp_")
        if not key:
            continue
        current = merged.get(key)
        if current is None:
            merged[key] = {
                "name": entry["name"],
                "tools": entry.get("tools", 0),
                "sources": list(entry.get("sources", [])),
                "description": entry.get("description", ""),
                "host": entry.get("host", ""),
            }
            continue
        current["tools"] = max(current["tools"], entry.get("tools", 0))
        for source in entry.get("sources", []):
            if source not in current["sources"]:
                current["sources"].append(source)
        if entry.get("description") and not current["description"]:
            current["description"] = entry["description"]
    return [merged[key] for key in sorted(merged)]


def _short(text, limit=110):
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "…"


def _scan_plugins(home, warnings):
    base = home / ".trae-cn"
    config = _load_json(base / "plugin-config.json", warnings, "plugin-config.json") or {}
    enabled_map = config.get("plugins") if isinstance(config.get("plugins"), dict) else {}

    manifests = {}
    plugins_root = base / "plugins"
    if plugins_root.is_dir():
        try:
            for manifest_path in sorted(plugins_root.rglob(".trae-plugin/plugin.json")):
                data = _load_json(manifest_path, warnings, f"plugin manifest {manifest_path}")
                if isinstance(data, dict):
                    key = data.get("name") or manifest_path.parent.parent.parent.name
                    manifests.setdefault(key, (data, manifest_path))
        except OSError as exc:
            _warn(warnings, f"plugin manifest scan failed: {exc}")

    installed = _load_json(base / "installed-plugins.json", warnings, "installed-plugins.json")
    entries = []
    if isinstance(installed, dict):
        data = installed.get("data") if isinstance(installed.get("data"), dict) else {}
        for marketplace in data.get("marketplaces", []) or []:
            if not isinstance(marketplace, dict):
                continue
            for plugin in marketplace.get("plugins", []) or []:
                if isinstance(plugin, dict):
                    entries.append(plugin)

    def manifest_servers(manifest):
        if not isinstance(manifest, dict):
            return []
        mcp = manifest.get("mcpServers")
        if isinstance(mcp, dict):
            return list(mcp)
        if isinstance(mcp, list):
            return [str(item) for item in mcp]
        return []

    plugins = []
    seen = set()
    for plugin in entries:
        pid = plugin.get("plugin_id") or plugin.get("name") or "unknown"
        name = (
            plugin.get("origin_plugin_name")
            or plugin.get("display_name")
            or plugin.get("name")
            or pid
        )
        manifest = None
        manifest_path = None
        source = plugin.get("source") if isinstance(plugin.get("source"), dict) else {}
        source_path = source.get("path")
        if source_path:
            candidate = Path(source_path) / ".trae-plugin" / "plugin.json"
            if candidate.is_file():
                manifest_path = candidate
                manifest = _load_json(candidate, warnings, f"plugin manifest {candidate}")
        if not isinstance(manifest, dict):
            manifest, manifest_path = manifests.get(name, (None, None))
        plugin_path = source_path or (
            manifest_path.parent.parent if manifest_path is not None else None
        )
        state = enabled_map.get(pid)
        if isinstance(state, dict) and state.get("user_enabled") is True:
            enabled = "enabled"
        elif isinstance(state, dict) and state.get("user_enabled") is False:
            enabled = "disabled"
        else:
            enabled = "unknown"
        plugins.append({
            "id": pid,
            "name": name,
            "version": plugin.get("version") or "?",
            "enabled": enabled,
            "description": plugin.get("description") or "",
            "mcp": manifest_servers(manifest),
            "path": str(plugin_path) if plugin_path else "",
        })
        seen.add(pid)
        seen.add(name)

    for name, (manifest, manifest_path) in sorted(manifests.items()):
        if name in seen:
            continue
        plugins.append({
            "id": f"local:{name}",
            "name": name,
            "version": manifest.get("version") or "?",
            "enabled": "unknown",
            "description": manifest.get("description") or "",
            "mcp": manifest_servers(manifest),
            "path": str(manifest_path.parent.parent),
        })
    return plugins


def _scan_mcp(home, root, plugins, warnings, appdata=None):
    servers = {}

    def key_for(name):
        return name.strip().lower().removeprefix("mcp_")

    def add(name, tools, source, description=""):
        if not name:
            return
        name = str(name)
        key = key_for(name)
        entry = servers.get(key)
        if entry is None:
            entry = {"name": name, "tools": 0, "sources": [], "description": ""}
            servers[key] = entry
        elif (
            name
            and not name.lower().startswith("mcp_")
            and entry["name"].lower().startswith("mcp_")
        ):
            entry["name"] = name
        entry["tools"] = max(entry["tools"], tools)
        if description:
            entry["description"] = description
        if source and source not in entry["sources"]:
            entry["sources"].append(source)

    mcps_root = home / ".trae-cn" / "mcps"
    if mcps_root.is_dir():
        try:
            for metadata in sorted(mcps_root.rglob("SERVER_METADATA.json")):
                if not metadata.parent.name.startswith("mcp_"):
                    continue
                data = _load_json(metadata, warnings, f"MCP metadata {metadata}") or {}
                name = data.get("server_name") or metadata.parent.name
                tools_dir = metadata.parent / "tools"
                tools = len(list(tools_dir.glob("*.json"))) if tools_dir.is_dir() else 0
                add(name, tools, "mcp metadata", data.get("description") or "")
        except OSError as exc:
            _warn(warnings, f"MCP metadata scan failed: {exc}")

    mcp_json = root / ".trae" / "mcp.json"
    if mcp_json.is_file():
        data = _load_json(mcp_json, warnings, ".trae/mcp.json")
        if isinstance(data, dict):
            spec = data.get("mcpServers") if isinstance(data.get("mcpServers"), dict) else data
            for name in spec:
                add(str(name), 0, ".trae/mcp.json")

    appdata = (
        Path(appdata)
        if appdata is not None
        else Path(os.environ.get("APPDATA") or (Path(home) / "AppData" / "Roaming"))
    )
    user_mcp = appdata / "Trae CN" / "User" / "mcp.json"
    if not user_mcp.is_file():
        posix_mcp = Path(home) / ".config" / "Trae CN" / "User" / "mcp.json"
        if posix_mcp.is_file():
            user_mcp = posix_mcp
    if user_mcp.is_file():
        data = _load_json(user_mcp, warnings, "Trae user mcp.json")
        if isinstance(data, dict):
            spec = data.get("mcpServers")
            if not isinstance(spec, dict):
                spec = data.get("servers")
            if isinstance(spec, dict):
                for name in spec:
                    add(str(name), 0, "trae user config")

    for plugin in plugins:
        if plugin["enabled"] == "disabled":
            continue
        for name in plugin["mcp"]:
            add(name, 0, f"plugin:{plugin['id']}")

    return [servers[key] for key in sorted(servers)]


def _scan_clis():
    clis = []
    for name in CLI_NAMES:
        path = shutil.which(name)
        if path:
            clis.append({"name": name, "path": path})
    return clis


def _display(path, root, home):
    path = Path(path)
    for base, prefix in ((home, "~"), (root, "")):
        try:
            relative = path.relative_to(base)
        except ValueError:
            continue
        text = relative.as_posix()
        return f"{prefix}/{text}" if prefix else (text or ".")
    return str(path)


def scan(root, home, appdata=None, agents="auto"):
    """Scan the project and the installed agents for skills, plugins, and MCPs."""
    root = Path(root)
    home = Path(home)
    warnings = []
    selected = detect_agents(home, agents)

    project_skills = _scan_skill_dir(root / ".trae" / "skills", "project", warnings)
    project_skills += _scan_skill_dir(root / ".agents" / "skills", "project", warnings)

    agents_data = {}
    plugins = []

    if "trae" in selected:
        config = HOSTS["trae"]
        trae_home = _host_home(home, config)
        user_skills = _scan_skill_dir(home / ".trae-cn" / "skills", "user", warnings)
        builtin_skills = _scan_skill_dir(
            home / ".trae-cn" / "builtin_skills", "builtin", warnings)
        plugin_skills = _scan_skill_dir(
            home / ".trae-cn" / "plugins", "plugin", warnings, only_skills=True)
        trae_plugins = _scan_plugins(home, warnings)
        disabled_paths = [
            Path(plugin["path"]) for plugin in trae_plugins
            if plugin["enabled"] == "disabled" and plugin["path"]
        ]
        plugin_skills = [
            skill for skill in plugin_skills
            if not any(
                Path(skill["path"]).is_relative_to(path) for path in disabled_paths
            )
        ]
        trae_mcps = _scan_mcp(home, root, trae_plugins, warnings, appdata)
        for entry in (
            user_skills + builtin_skills + plugin_skills + trae_plugins + trae_mcps
        ):
            entry["host"] = "trae"
        plugin_skills = _dedupe_skills(plugin_skills)
        agents_data["trae"] = {
            "label": config["label"],
            "home": _display(trae_home, root, home),
            "present": trae_home.is_dir(),
            "skills": user_skills + builtin_skills + plugin_skills,
            "plugins": trae_plugins,
            "mcps": trae_mcps,
        }
        plugins.extend(trae_plugins)

    for host in selected:
        if host == "trae":
            continue
        config = HOSTS[host]
        host_home = _host_home(home, config)
        host_skills = _scan_host_skills(home, host, config, warnings)
        host_plugin_skills = _scan_host_plugin_skills(
            home, host, config, warnings)
        host_plugins = _scan_host_plugins(home, host, config, warnings)
        host_mcps = _scan_host_mcps(home, host, config, warnings)
        for plugin in host_plugins:
            for name in plugin["mcp"]:
                host_mcps.append({
                    "name": name,
                    "tools": 0,
                    "sources": [f"plugin:{plugin['id']}"],
                    "description": "",
                    "host": host,
                })
        agents_data[host] = {
            "label": config["label"],
            "home": _display(host_home, root, home),
            "present": host_home.is_dir(),
            "skills": host_skills + host_plugin_skills,
            "plugins": host_plugins,
            "mcps": _merge_mcps(host_mcps),
        }
        plugins.extend(host_plugins)

    all_mcps = []
    for info in agents_data.values():
        all_mcps.extend(info["mcps"])

    return {
        "project_skills": project_skills,
        "agents": agents_data,
        "plugins": plugins,
        "mcp_servers": _merge_mcps(all_mcps),
        "clis": _scan_clis(),
        "warnings": warnings,
    }


MAX_COMPACT_PLUGINS = 20


def _dedupe_skills(skills):
    seen = set()
    results = []
    for skill in skills:
        key = (skill.get("host", ""), skill.get("name", ""))
        if key in seen:
            continue
        seen.add(key)
        results.append(skill)
    return results


def _format_items(items, name_key="name", desc_key="description", limit=None):
    if not items:
        return "none"
    shown = items if limit is None else items[:limit]
    parts = []
    for item in shown:
        name = item.get(name_key) or item.get("id") or "?"
        description = _short(item.get(desc_key) or "")
        parts.append(f"`{name}`" + (f" — {description}" if description else ""))
    text = "; ".join(parts)
    if limit is not None and len(items) > limit:
        text += f"; … and {len(items) - limit} more"
    return text


def _format_plugins(items, limit=None):
    if not items:
        return "none"
    shown = items if limit is None else items[:limit]
    parts = []
    for item in shown:
        name = item.get("name") or item.get("id") or "?"
        version = item.get("version") or "?"
        description = _short(item.get("description") or "")
        suffix = f" {version}" if version != "?" else ""
        parts.append(f"`{name}`{suffix}" + (f" — {description}" if description else ""))
    text = "; ".join(parts)
    if limit is not None and len(items) > limit:
        text += f"; … and {len(items) - limit} more"
    return text


def _format_mcps(items, limit=None):
    if not items:
        return "none"
    shown = items if limit is None else items[:limit]
    parts = []
    for item in shown:
        name = item.get("name") or "?"
        description = _short(item.get("description") or "")
        parts.append(
            f"`{name}` ({item.get('tools', 0)} tools)"
            + (f" — {description}" if description else "")
        )
    text = "; ".join(parts)
    if limit is not None and len(items) > limit:
        text += f"; … and {len(items) - limit} more"
    return text


def render(data, root, home):
    """Render the compact per-agent capability inventory for ``data``."""
    now = datetime.now().isoformat(timespec="seconds")
    lines = [
        f"# Capability inventory ({now})",
        "",
        "> Honest boundary: **filesystem and config scan only** — no network.",
        "> Session caches may be stale; remote marketplace items that are not",
        "> installed are absent. Items are listed by agent and kind; match a",
        "> task by name and description.",
        "> Regenerate with `python scripts/osp_capabilities.py`; `--full` writes",
        "> `.osp/capabilities-full.json` with every skill, plugin, and MCP.",
        "> Do not read that file whole; query it with",
        "> `python scripts/osp_capabilities.py --find <text>` plus optional",
        "> `--agent <id>` and `--kind skills|plugins|mcps`.",
        "",
        "## Agents",
        "",
        "| Agent | Home | Present | Skills | Plugins | MCPs |",
        "|---|---|---|---|---|---|",
    ]
    agents = data.get("agents", {})
    for info in agents.values():
        present = "yes" if info.get("present") else "no"
        lines.append(
            f"| {info.get('label', '?')} | `{info.get('home', '?')}` | "
            f"{present} | {len(info.get('skills', []))} | "
            f"{len(info.get('plugins', []))} | {len(info.get('mcps', []))} |"
        )

    lines += ["", "## Per-agent inventory", ""]
    for info in agents.values():
        lines.append(f"### {info.get('label', '?')}")
        lines.append("")
        lines.append(f"- Home: `{info.get('home', '?')}`")
        skills = info.get("skills", [])
        plugins = info.get("plugins", [])
        lines.append(
            f"- Skills: {len(skills)} installed (run `--full` for the list)"
        )
        lines.append(
            f"- Plugins: {_format_plugins(plugins, limit=MAX_COMPACT_PLUGINS)}"
        )
        lines.append(f"- MCPs: {_format_mcps(info.get('mcps', []))}")
        lines.append("")

    enabled = sum(1 for p in data["plugins"] if p["enabled"] == "enabled")
    disabled = sum(1 for p in data["plugins"] if p["enabled"] == "disabled")
    unknown = sum(1 for p in data["plugins"] if p["enabled"] == "unknown")
    cli_names = ", ".join(c["name"] for c in data["clis"]) or "none"
    lines += [
        "",
        "## Counts",
        "",
        f"- project skill files (nested included): {len(data['project_skills'])}",
        f"- agents: {len(agents)}",
        f"- installed skills (per-agent sum): "
        f"{sum(len(info.get('skills', [])) for info in agents.values())}",
        f"- plugins: {len(data['plugins'])} (enabled: {enabled}, disabled: {disabled}, "
        f"unknown: {unknown})",
        f"- MCP servers: {len(data['mcp_servers'])}",
        f"- CLIs available: {len(data['clis'])}/{len(CLI_NAMES)} ({cli_names})",
        "",
        "## Warnings",
        "",
    ]
    if data["warnings"]:
        for warning in data["warnings"]:
            lines.append(f"- {warning}")
    else:
        lines.append("- (none)")

    return "\n".join(lines) + "\n"


def _name_map(items):
    return {
        str(item.get("name") or "?"): _short(item.get("description") or "")
        for item in items
    }


def full_inventory(data):
    """Per-agent dictionaries of skill, plugin, and MCP name -> description."""
    return {
        host: {
            kind: _name_map(info.get(kind, []))
            for kind in ("skills", "plugins", "mcps")
        }
        for host, info in data.get("agents", {}).items()
    }


def render_full(data):
    """Serialize the full inventory as compact JSON."""
    return json.dumps(
        full_inventory(data), ensure_ascii=False, separators=(",", ":"))


KINDS = ("skills", "plugins", "mcps")


def load_full(root):
    """Load `.osp/capabilities-full.json`; return (inventory, error)."""
    path = Path(root) / ".osp" / "capabilities-full.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None, f"{path.as_posix()} is missing; run with --full"
    except (OSError, ValueError) as exc:
        return None, f"{path.as_posix()} is unreadable: {exc}"
    if not isinstance(data, dict):
        return None, f"{path.as_posix()} is not a JSON object"
    return data, ""


def query_inventory(inventory, text=None, agent=None, kind=None):
    """Return matching {agent, kind, name, description} rows, sorted."""
    needle = (text or "").strip().lower()
    matches = []
    for host, kinds in inventory.items():
        if agent and host != agent:
            continue
        if not isinstance(kinds, dict):
            continue
        for current_kind in KINDS:
            if kind and current_kind != kind:
                continue
            entries = kinds.get(current_kind)
            if not isinstance(entries, dict):
                continue
            for name, description in entries.items():
                description = str(description or "")
                if needle and (
                    needle not in str(name).lower()
                    and needle not in description.lower()
                ):
                    continue
                matches.append({
                    "agent": host,
                    "kind": current_kind,
                    "name": str(name),
                    "description": description,
                })
    matches.sort(
        key=lambda item: (item["agent"], item["kind"], item["name"].lower()))
    return matches


def print_query(root, args):
    """Print bounded inventory matches; the full JSON is never read whole."""
    inventory, error = load_full(root)
    if inventory is None:
        print(f"capability query skipped: {error}")
        return
    matches = query_inventory(inventory, args.find, args.agent, args.kind)
    total = len(matches)
    if args.limit and args.limit > 0:
        matches = matches[: args.limit]
    filters = []
    if args.find:
        filters.append(f"find={args.find!r}")
    if args.agent:
        filters.append(f"agent={args.agent}")
    if args.kind:
        filters.append(f"kind={args.kind}")
    suffix = f" ({', '.join(filters)})" if filters else ""
    print(f"Capability matches: {total}{suffix}")
    if not matches:
        print("- (none)")
        return
    for item in matches:
        description = _short(item["description"], 100)
        print(
            f"- {item['agent']}/{item['kind']} `{item['name']}`"
            + (f" — {description}" if description else "")
        )
    if len(matches) < total:
        print(
            f"- … showing {len(matches)} of {total}; raise --limit or "
            "narrow --agent/--kind"
        )


def write(root, home=None, result=None, appdata=None, agents="auto", full=False):
    """Write `.osp/capabilities.md` and return its path."""
    root = Path(root)
    home = Path(home) if home is not None else Path.home()
    data = result if result is not None else scan(
        root, home, appdata, agents=agents)
    path = root / ".osp" / "capabilities.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(data, root, home), encoding="utf-8")
    if full:
        full_path = root / ".osp" / "capabilities-full.json"
        full_path.write_text(render_full(data), encoding="utf-8")
    return path


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--agents", default="auto")
    parser.add_argument("--full", action="store_true")
    parser.add_argument(
        "--find", metavar="TEXT",
        help="search the full inventory by name or description")
    parser.add_argument("--agent", help="limit the query to one agent id")
    parser.add_argument(
        "--kind", choices=KINDS, help="limit the query to one kind")
    parser.add_argument(
        "--limit", type=int, default=20,
        help="max query matches; 0 shows all (default 20)")
    args = parser.parse_args(argv)
    root = Path(os.environ.get("TRAE_PROJECT_DIR") or os.getcwd())
    if args.find is not None or args.agent or args.kind:
        print_query(root, args)
        return 0
    home = Path.home()
    appdata = os.environ.get("APPDATA")
    try:
        data = scan(root, home, appdata, agents=args.agents)
        path = write(root, home, result=data, appdata=appdata, full=args.full)
        print(f"Capability inventory written: {path}")
        print(
            f"- agents: {len(data['agents'])}; "
            f"project skills: {len(data['project_skills'])}; "
            f"plugins: {len(data['plugins'])}; "
            f"MCP servers: {len(data['mcp_servers'])}; "
            f"CLIs: {len(data['clis'])}/{len(CLI_NAMES)}"
        )
    except Exception as exc:  # honest degradation: never break the agent flow
        print(f"capability scan degraded: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
