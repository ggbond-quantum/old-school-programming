#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Assemble the portable OSP plugin package.

One canonical source, several hosts: the build copies the payload dirs, writes
a Trae manifest (``.trae-plugin/plugin.json``) and a Claude Code manifest
(``.claude-plugin/plugin.json``), then optionally installs the tree into the
local Trae plugin registry. Standard library only; no hashes.
"""

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.version import VERSION  # noqa: E402

PLUGIN_NAME = "old-school-programming"
PAYLOAD_DIRS = ("skills", "templates", "rules", "scripts")
ROLE_SOURCE = ".osp/roles"
ROLE_EXCLUDE = {"worklog.jsonl", "worklog.lock"}
SKIP_PARTS = {"__pycache__", ".pytest_cache"}
SKIP_SUFFIXES = (".pyc", ".tmp")
DESCRIPTION = (
    "Old-school programming discipline for AI agents: small runnable steps, "
    "evidence gates, role-based workflows, and a cross-session task board."
)
KEYWORDS = [
    "old-school-programming",
    "tdd",
    "workflow",
    "skills",
    "roles",
    "kanban",
    "trae",
    "claude-code",
    "codex",
]
DEFAULT_PROMPTS = [
    "Initialize OSP in this project with the osp-init skill.",
    "Run a requirement or bug end-to-end with the osp-workflow skill.",
    "Show my status with the osp-status skill.",
]
SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="20" fill="#2563EB"/>
  <text x="64" y="82" font-family="Segoe UI, Arial, sans-serif" font-size="40" font-weight="700" text-anchor="middle" fill="#FFFFFF">OSP</text>
</svg>
"""
AGENTS = """# OSP — Old-School Programming

- Read `skills/old-school-programming/SKILL.md` before coding.
- Read `skills/osp-workflow/SKILL.md` for structured tasks.
- Read role bundles from the project's `.osp/roles/<id>/role.toml` + `SKILL.md`.
- Wire hooks and the Git commit gate with `python scripts/osp_install.py --target <project>`.
"""
README = """# Old-School Programming

One portable package for Trae, Claude Code, and Codex.

- `skills/` — the old-school coding skill, the workflow skill, role skills,
  and the documented skills (init / status / why / arm / doc / board /
  bootstrap).
- `roles/` (packaged templates, seeded into `.osp/roles/` in a project),
  `templates/`, `rules/`, `scripts/` — the full OSP payload.
- `.trae-plugin/plugin.json` — Trae manifest; `.claude-plugin/plugin.json` —
  Claude Code manifest. Both point `skills` at `./skills/`.
- `hooks/trae-hooks.json` — the OSP hook wiring.
- `assets/osp.svg`, `AGENTS.md` — host-neutral entry points.

Build and install from the repo checkout:

```bash
python scripts/osp_package.py --install
```
"""


class PackageError(Exception):
    """A refusal the CLI must show and exit 1 on."""


def _skip(path: Path) -> bool:
    if path.name.endswith(SKIP_SUFFIXES):
        return True
    return any(part in SKIP_PARTS for part in path.parts)


def _copy_tree(source, destination) -> list:
    """Copy files under ``source`` into ``destination``, skipping caches."""
    source = Path(source)
    destination = Path(destination)
    written = []
    for path in sorted(source.rglob("*")):
        if _skip(path):
            continue
        target = destination / path.relative_to(source)
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        written.append(target)
    return written


def _copy_roles(source, destination) -> list:
    """Copy role packages, excluding per-project worklogs and locks."""
    source = Path(source)
    destination = Path(destination)
    written = []
    for path in sorted(source.rglob("*")):
        if _skip(path) or path.name in ROLE_EXCLUDE:
            continue
        target = destination / path.relative_to(source)
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        written.append(target)
    return written


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _write_json(path: Path, data) -> Path:
    return _write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def _count_skills(root: Path) -> int:
    return sum(1 for item in Path(root).iterdir() if (item / "SKILL.md").is_file())


def _manifests(version: str) -> dict:
    common = {
        "name": PLUGIN_NAME,
        "version": version,
        "description": DESCRIPTION,
        "author": {"name": "OSP"},
        "keywords": KEYWORDS,
        "skills": "./skills/",
    }
    trae = dict(common)
    trae["interface"] = {
        "displayName": "Old-School Programming",
        "shortDescription": "Small steps, real evidence, honest done.",
        "longDescription": DESCRIPTION,
        "developerName": "OSP",
        "category": "Developer Tools",
        "capabilities": ["Interactive", "Read", "Write"],
        "defaultPrompt": list(DEFAULT_PROMPTS),
        "brandColor": "#2563EB",
        "screenshots": [],
        "composerIcon": "./assets/osp.svg",
        "logo": "./assets/osp.svg",
    }
    return {"trae": trae, "claude": common}


def build(out, version=VERSION, repo=None) -> dict:
    """Rebuild ``out`` as the portable package and return its summary."""
    repo = Path(repo or Path(__file__).resolve().parents[1]).resolve()
    out = Path(out).expanduser().resolve()
    if repo.is_relative_to(out):
        raise PackageError(f"output directory is the repo root or its ancestor: {out}")
    for name in PAYLOAD_DIRS + (ROLE_SOURCE,):
        source = (repo / name).resolve()
        if out.is_relative_to(source) or source.is_relative_to(out):
            raise PackageError(f"output directory overlaps payload source: {out}")

    if out.exists():
        if not out.is_dir():
            raise PackageError(f"output path is not a directory: {out}")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    for name in PAYLOAD_DIRS:
        source = repo / name
        if not source.is_dir():
            raise PackageError(f"missing payload directory: {source}")
        _copy_tree(source, out / name)

    role_source = repo / ROLE_SOURCE
    if not role_source.is_dir():
        raise PackageError(f"missing role source: {role_source}")
    _copy_roles(role_source, out / "roles")

    from scripts import osp_install

    (out / "hooks").mkdir(parents=True, exist_ok=True)
    _write_json(out / "hooks" / "trae-hooks.json", osp_install.HOOK_TEMPLATE)

    manifests = _manifests(version)
    _write_json(out / ".trae-plugin" / "plugin.json", manifests["trae"])
    _write_json(out / ".claude-plugin" / "plugin.json", manifests["claude"])
    _write(out / "assets" / "osp.svg", SVG)
    _write(out / "AGENTS.md", AGENTS)
    _write(out / "README.md", README)

    return {
        "out": out,
        "skills": _count_skills(out / "skills"),
        "files": sum(1 for path in out.rglob("*") if path.is_file()),
    }


def install(package_dir, install_root, version=VERSION) -> Path:
    """Copy the built tree to ``<root>/<name>/<version>`` and mark it installed.

    Sibling version directories under the same plugin name are pruned so only
    the newly installed version survives.
    """
    version_path = Path(version)
    if (
        version in ("", ".", "..")
        or "/" in version
        or "\\" in version
        or version_path.drive
        or version_path.is_absolute()
        or len(version_path.parts) != 1
    ):
        raise PackageError("plugin version must be a safe single path component")
    package_dir = Path(package_dir).expanduser().resolve()
    plugin_dir = Path(install_root).expanduser().resolve() / PLUGIN_NAME
    target = plugin_dir / version
    if not package_dir.is_dir():
        raise PackageError(f"package directory does not exist: {package_dir}")
    if target.exists():
        shutil.rmtree(target)
    plugin_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(package_dir, target)
    for sibling in plugin_dir.iterdir():
        if sibling.is_dir() and sibling.name != version:
            shutil.rmtree(sibling)
    _write_json(
        target / ".success",
        {
            "plugin_name": PLUGIN_NAME,
            "registry": "local",
            "version": version,
            "name": f"local:{PLUGIN_NAME}",
            "installed_at": int(time.time()),
        },
    )
    return target


def default_install_root() -> Path:
    """The local Trae plugin registry on this machine."""
    try:
        home = Path.home()
    except (OSError, RuntimeError) as error:
        raise PackageError(f"could not resolve home directory: {error}") from error
    return home / ".trae-cn" / "plugins" / "local"


def repo_root() -> Path:
    return ROOT


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Build the portable OSP plugin package and install it locally."
    )
    parser.add_argument("--out", default=None, help="output directory (default: plugin/)")
    parser.add_argument("--install", action="store_true", help="install the built package")
    parser.add_argument(
        "--install-root",
        default=None,
        help="local Trae plugin registry (default: ~/.trae-cn/plugins/local)",
    )
    parser.add_argument("--version", default=VERSION)
    return parser.parse_args(argv)


def main(argv=None, repo=None) -> int:
    args = parse_args(argv)
    repo = Path(repo or repo_root()).resolve()
    out = Path(args.out) if args.out else repo / "plugin"

    try:
        summary = build(out, version=args.version, repo=repo)
        target = None
        if args.install:
            root = (
                Path(args.install_root).expanduser()
                if args.install_root
                else default_install_root()
            )
            target = install(summary["out"], root, version=args.version)
    except (PackageError, OSError) as error:
        print(f"package failed: {error}", file=sys.stderr)
        return 1

    print(
        f"built {summary['out']} "
        f"({summary['skills']} skills, {summary['files']} files)"
    )
    if target is not None:
        print(f"installed {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
