#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:capabilities — native capability handoff table (L0).

Scans the project and the Trae home for skills, plugins, MCP servers, and
common CLIs, then writes `.osp/capabilities.md` with a capability-domain
handoff table, per-source counts, missing domains, and an honest boundary.

Filesystem/config scan only: no network, no live session state. Remote
marketplace items that are not installed do not appear here. Every read or
parse failure degrades to a warning in the table; the script always exits 0.
"""

import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

DOMAINS = {
    "references": {
        "primary": ("zotero",),
        "also": ("paper-lookup", "citation-management"),
        "handoff": "文献/引用 — bibliographies, citations, BibTeX, paper libraries.",
        "missing": "install/configure Zotero or a citation skill/MCP.",
    },
    "nvidia": {
        "primary": ("aiq-deploy", "aiq-research", "omniverse-", "cuopt-",
                    "dynamo-", "nemoclaw-", "physical-ai-"),
        "also": ("optimize-for-gpu",),
        "handoff": "NVIDIA 生态 — GPU/CUDA, Omniverse, NIM, AI-Q, cuOpt.",
        "missing": "install or enable an NVIDIA skill/plugin/MCP.",
    },
    "browser": {
        "primary": ("browser", "agent-browser", "webapp-testing", "playwright"),
        "also": ("browse",),
        "handoff": "浏览器/UI — page automation, scraping, UI tests.",
        "missing": "install a browser skill/plugin or a Playwright MCP.",
    },
    "deployment": {
        "primary": ("deployment", "land-and-deploy", "setup-deploy", "canary"),
        "also": ("ship",),
        "handoff": "部署/运维 — deploy, release, canary, infra status.",
        "missing": "install a deployment skill/plugin/MCP.",
    },
    "design": {
        "primary": ("trae-design", "design-", "frontend-design", "figma"),
        "also": ("design-consultation",),
        "handoff": "设计/视觉 — UI design, design systems, Figma.",
        "missing": "install a design skill/plugin or a Figma MCP.",
    },
    "office_docs": {
        "primary": ("office-plugin", "docx", "pdf", "xlsx", "doc page"),
        "also": ("document-generate",),
        "handoff": "文档/办公 — DOCX/PDF/XLSX/PPTX creation or editing.",
        "missing": "install an office/document skill or plugin.",
    },
    "security": {
        "primary": ("security-review", "security-best-practices", "cso"),
        "also": ("security-audit",),
        "handoff": "安全 — security review, audit, secret scanning.",
        "missing": "install a security skill/plugin/MCP.",
    },
    "web_research": {
        "primary": ("deep-research", "research", "exa-search", "parallel-web",
                    "web-content-fetcher"),
        "also": (),
        "handoff": "外部检索 — market/web search, literature, external evidence.",
        "missing": "install a web-research skill/plugin/MCP.",
    },
    "issue_tracker": {
        "primary": ("gh-cli", "pr", "triage"),
        "also": ("git-commit",),
        "handoff": "Issue/PR — tracker operations, triage, PR workflows.",
        "missing": "install a tracker skill/plugin/MCP or the gh CLI.",
    },
    "media": {
        "primary": ("scientific-slides", "pptx-posters", "infographics",
                    "generate-image"),
        "also": ("html-report-presentation",),
        "handoff": "媒体/演示 — slides, posters, video, images, infographics.",
        "missing": "install a media/presentation skill/plugin.",
    },
    "code_intelligence": {
        "primary": ("improve-codebase-architecture", "codebase-design", "codebase"),
        "also": (),
        "handoff": "代码理解 — codebase index, review, architecture, refactors. "
                   "Deep module analysis: install the external TopoCodology CLI (`topo`).",
        "missing": "install a code-intelligence skill/plugin or enable the native index.",
    },
    "mcp_external": {
        "primary": (),
        "also": (),
        "handoff": "其他 MCP — MCP servers available outside the domains above.",
        "missing": "install or configure another MCP server.",
    },
}

CLI_NAMES = ("node", "python", "uv", "git", "gh", "glab", "docker", "npm", "pnpm")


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


def _pattern_match(text, pattern):
    """Match a curated domain pattern against a capability name.

    Short tokens (<=4) must match the whole name; a trailing ``-`` means
    prefix (``omniverse-``); everything else is a substring.
    """
    text = text.lower()
    pattern = pattern.lower()
    if len(pattern) <= 4:
        return text == pattern
    if pattern.endswith("-"):
        return text.startswith(pattern) or text == pattern[:-1]
    return pattern in text


def _domain_sources(items, domain):
    """Curated priority matches for one domain; OSP project skills are absent.

    ``items`` only carries external capabilities (user, builtin, plugin, MCP).
    Ordering is priority list first, then skill/plugin/MCP, then label.
    """
    config = DOMAINS[domain]
    priorities = list(config["primary"]) + list(config["also"])
    matched = []
    for item in items:
        best = None
        for index, pattern in enumerate(priorities):
            if _pattern_match(item["name"], pattern) or _pattern_match(item["text"], pattern):
                best = index
                break
        if best is not None:
            matched.append((best, item["rank"], item["label"]))
    matched.sort()
    sources = []
    for _, _, label in matched:
        if label not in sources:
            sources.append(label)
    return sources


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


def _scope(root, home, data, warnings):
    base = home / ".trae-cn"

    def row(label, path, count):
        path = Path(path)
        if path.exists():
            status = f"present ({count})" if count is not None else "present"
        else:
            status = "absent"
        return {"label": label, "path": _display(path, root, home), "status": status}

    return [
        row("project skill files (.trae/skills)", root / ".trae" / "skills",
            len(data["project_skills"])),
        row("project skill files (.agents/skills)", root / ".agents" / "skills",
            len(data["project_skills"])),
        row("user skill files", base / "skills", len(data["user_skills"])),
        row("builtin skill files", base / "builtin_skills", len(data["builtin_skills"])),
        row("plugin skill files", base / "plugins", len(data["plugin_skills"])),
        row("installed plugins", base / "installed-plugins.json", len(data["plugins"])),
        row("plugin config", base / "plugin-config.json", None),
        row("MCP metadata", base / "mcps", len(data["mcp_servers"])),
        row("project MCP config", root / ".trae" / "mcp.json", None),
        {
            "label": "CLIs (PATH)",
            "path": "-",
            "status": f"{len(data['clis'])}/{len(CLI_NAMES)} found",
        },
    ]


def scan(root, home, appdata=None):
    """Scan project + home for skills, plugins, MCP servers, and CLIs."""
    root = Path(root)
    home = Path(home)
    warnings = []

    project_skills = _scan_skill_dir(root / ".trae" / "skills", "project", warnings)
    project_skills += _scan_skill_dir(root / ".agents" / "skills", "project", warnings)
    user_skills = _scan_skill_dir(home / ".trae-cn" / "skills", "user", warnings)
    builtin_skills = _scan_skill_dir(home / ".trae-cn" / "builtin_skills", "builtin", warnings)
    plugin_skills = _scan_skill_dir(
        home / ".trae-cn" / "plugins", "plugin", warnings, only_skills=True
    )
    plugins = _scan_plugins(home, warnings)
    disabled_paths = [
        Path(plugin["path"]) for plugin in plugins
        if plugin["enabled"] == "disabled" and plugin["path"]
    ]
    plugin_skills = [
        skill for skill in plugin_skills
        if not any(Path(skill["path"]).is_relative_to(path) for path in disabled_paths)
    ]
    mcp_servers = _scan_mcp(home, root, plugins, warnings, appdata)
    clis = _scan_clis()

    # Domain handoff sources are native capabilities only. Project skills are
    # OSP process, so they stay in the counts and never become a handoff source.
    items = []
    for skills, label in (
        (user_skills, "user"),
        (builtin_skills, "builtin"),
        (plugin_skills, "plugin"),
    ):
        for entry in skills:
            items.append({
                "kind": "skill",
                "rank": 0,
                "label": f"skill:{entry['name']} ({label})",
                "name": entry["name"],
                "text": entry["name"],
            })
    for plugin in plugins:
        if plugin["enabled"] == "disabled":
            continue
        items.append({
            "kind": "plugin",
            "rank": 1,
            "label": f"plugin:{plugin['id']}",
            "name": plugin["name"],
            "text": f"{plugin['id']} {plugin['name']}",
        })
    for server in mcp_servers:
        items.append({
            "kind": "mcp",
            "rank": 2,
            "label": f"mcp:{server['name']}",
            "name": server["name"],
            "text": server["name"],
        })

    domains = {}
    for domain in DOMAINS:
        if domain == "mcp_external":
            domains[domain] = [f"mcp:{server['name']}" for server in mcp_servers]
        else:
            domains[domain] = _domain_sources(items, domain)

    data = {
        "project_skills": project_skills,
        "user_skills": user_skills,
        "builtin_skills": builtin_skills,
        "plugin_skills": plugin_skills,
        "plugins": plugins,
        "mcp_servers": mcp_servers,
        "clis": clis,
        "domains": domains,
        "missing": [d for d in DOMAINS if not domains[d]],
        "warnings": warnings,
    }
    data["scope"] = _scope(root, home, data, warnings)
    return data


def render(data, root, home):
    """Render the capability handoff table for ``data``."""
    now = datetime.now().isoformat(timespec="seconds")
    lines = [
        f"# Capability handoff ({now})",
        "",
        "> Honest boundary: **filesystem and config scan only** — no network.",
        "> Session caches may be stale; remote marketplace items that are not",
        "> installed are absent. Regenerate with `python scripts/osp_capabilities.py`",
        "> or `python scripts/osp_init.py`.",
        "",
        "## Scan scope",
        "",
        "| Scope | Path | Status |",
        "|---|---|---|",
    ]
    for entry in data["scope"]:
        lines.append(f"| {entry['label']} | `{entry['path']}` | {entry['status']} |")

    lines += [
        "",
        "## Capability domains",
        "",
        "| Domain | Available | Detected source(s) | When to hand off |",
        "|---|---|---|---|",
    ]
    for domain, config in DOMAINS.items():
        hits = data["domains"].get(domain, [])
        available = "Available" if hits else "-"
        if hits:
            detected = f"Primary: {hits[0]}"
            also = hits[1:4]
            if also:
                detected += " — also: " + "; ".join(also)
        else:
            detected = "-"
        lines.append(f"| `{domain}` | {available} | {detected} | {config['handoff']} |")

    enabled = sum(1 for p in data["plugins"] if p["enabled"] == "enabled")
    disabled = sum(1 for p in data["plugins"] if p["enabled"] == "disabled")
    unknown = sum(1 for p in data["plugins"] if p["enabled"] == "unknown")
    cli_names = ", ".join(c["name"] for c in data["clis"]) or "none"
    lines += [
        "",
        "## Counts",
        "",
        f"- project skill files (nested included): {len(data['project_skills'])}",
        f"- user skill files (nested included): {len(data['user_skills'])}",
        f"- builtin skill files (nested included): {len(data['builtin_skills'])}",
        f"- plugin skill files (nested included): {len(data['plugin_skills'])}",
        f"- plugins: {len(data['plugins'])} (enabled: {enabled}, disabled: {disabled}, "
        f"unknown: {unknown})",
        f"- MCP servers: {len(data['mcp_servers'])}",
        f"- CLIs available: {len(data['clis'])}/{len(CLI_NAMES)} ({cli_names})",
        "",
        "## Missing domains",
        "",
    ]
    if data["missing"]:
        for domain in data["missing"]:
            lines.append(f"- `{domain}` — {DOMAINS[domain]['missing']}")
    else:
        lines.append("- (none)")

    lines += [
        "",
        "## Plugins",
        "",
        "| id | version | enabled | MCP servers |",
        "|---|---|---|---|",
    ]
    if data["plugins"]:
        for plugin in data["plugins"]:
            lines.append(
                f"| `{plugin['id']}` | {plugin['version']} | {plugin['enabled']} | "
                f"{len(plugin['mcp'])} |"
            )
    else:
        lines.append("| (none) | - | - | - |")

    lines += [
        "",
        "## MCP servers",
        "",
        "| server | tools | source |",
        "|---|---|---|",
    ]
    if data["mcp_servers"]:
        for server in data["mcp_servers"]:
            lines.append(
                f"| `{server['name']}` | {server['tools']} | "
                f"{'; '.join(server['sources'])} |"
            )
    else:
        lines.append("| (none) | - | - |")

    lines += ["", "## Warnings", ""]
    if data["warnings"]:
        for warning in data["warnings"]:
            lines.append(f"- {warning}")
    else:
        lines.append("- (none)")

    return "\n".join(lines) + "\n"


def write(root, home=None, result=None, appdata=None):
    """Write `.osp/capabilities.md` and return its path."""
    root = Path(root)
    home = Path(home) if home is not None else Path.home()
    data = result if result is not None else scan(root, home, appdata)
    path = root / ".osp" / "capabilities.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(data, root, home), encoding="utf-8")
    return path


def main(argv=None):
    root = Path(os.environ.get("TRAE_PROJECT_DIR") or os.getcwd())
    home = Path.home()
    appdata = os.environ.get("APPDATA")
    try:
        data = scan(root, home, appdata)
        path = write(root, home, result=data, appdata=appdata)
        enabled = sum(1 for p in data["plugins"] if p["enabled"] == "enabled")
        print(f"Capability handoff written: {path}")
        print(
            f"- skills: project {len(data['project_skills'])}, "
            f"user {len(data['user_skills'])}, "
            f"builtin {len(data['builtin_skills'])}, "
            f"plugin {len(data['plugin_skills'])}"
        )
        print(
            f"- plugins: {len(data['plugins'])} (enabled: {enabled}); "
            f"MCP servers: {len(data['mcp_servers'])}; "
            f"CLIs available: {len(data['clis'])}/{len(CLI_NAMES)}"
        )
        missing = data["missing"] or ["none"]
        print("- missing domains: " + ", ".join(missing))
    except Exception as exc:  # honest degradation: never break the agent flow
        print(f"capability scan degraded: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
