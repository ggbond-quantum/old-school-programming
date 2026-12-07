#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Wire an OSP project without a server, database, or runtime daemon.

The installer is intentionally small:

- merge OSP entries into ``.trae/hooks.json`` (absolute hook path, backup kept);
- install ``pre-commit`` / ``commit-msg`` / ``post-commit`` Git hooks that call
  ``scripts/osp_commit_gate.py``;
- write ``.osp/config.json`` and ``.osp/install.json``;
- optionally seed missing role packages under ``roles/`` and empty worklogs
  under ``.osp/roles/``.

Standard library only. It never starts a server, creates a venv, edits PATH, or
writes outside the target project (except the target's own ``.git/hooks``).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.version import VERSION  # noqa: E402

ROLE_FILES = ("role.toml", "SKILL.md", "SOUL.md")

HOOK_MATCHER = "Write|Edit|Replace|Apply|FileEdit|FileWrite|Save"
HOOK_COMMAND = "python scripts/osp_hook.py"
HOOK_TEMPLATE = {
    "version": 1,
    "hooks": {
        "SessionStart": [
            {"hooks": [{"type": "command", "command": HOOK_COMMAND, "timeout": 10}]}
        ],
        "PreToolUse": [
            {
                "matcher": HOOK_MATCHER,
                "hooks": [
                    {"type": "command", "command": HOOK_COMMAND, "timeout": 10}
                ],
            }
        ],
        "PostToolUse": [
            {
                "matcher": HOOK_MATCHER,
                "hooks": [
                    {"type": "command", "command": HOOK_COMMAND, "timeout": 10}
                ],
            }
        ],
        "Stop": [
            {
                "loop_limit": 3,
                "hooks": [
                    {"type": "command", "command": HOOK_COMMAND, "timeout": 10}
                ],
            }
        ],
    },
}

GIT_HOOKS = {
    "pre-commit": 'python "{repo}/scripts/osp_commit_gate.py" --stage pre-commit',
    "commit-msg": 'python "{repo}/scripts/osp_commit_gate.py" --stage commit-msg "$1"',
    "post-commit": 'python "{repo}/scripts/osp_commit_gate.py" --stage post-commit',
}
GIT_START = "# >>> OSP commit gate (managed by scripts/osp_install.py)"
GIT_END = "# <<< OSP commit gate"

USER_ONLY_HOSTS = {"kimi", "hermes", "opencode"}
PLUGIN_NATIVE_HOSTS = {"claude", "cursor"}
INSTALLER_HOSTS = {
    "trae": {"path": ".trae/hooks.json", "kind": "hooks"},
    "codex": {"path": ".codex/hooks.json", "kind": "hooks"},
    "gemini": {"path": ".gemini/settings.json", "kind": "settings"},
    "qwen": {"path": ".qwen/settings.json", "kind": "settings"},
    "factory": {"path": ".factory/hooks.json", "kind": "hooks"},
}
HOST_DIRS = {
    "trae": ".trae",
    "claude": ".claude",
    "cursor": ".cursor",
    "codex": ".codex",
    "gemini": ".gemini",
    "qwen": ".qwen",
    "factory": ".factory",
    "kimi": ".kimi",
    "hermes": ".hermes",
    "opencode": ".opencode",
}
ALL_HOSTS = tuple(HOST_DIRS)
LEGACY_PLUGIN_NAME = "old-school-programming"


def _legacy_roots(home=None) -> list:
    home = Path(home or Path.home())
    return [
        home / ".trae-cn" / "plugins" / "local",
        home / ".trae" / "plugins" / "local",
        home / ".claude" / "plugins" / "cache",
    ]


def detect_legacy_plugins(home=None) -> list:
    """Return legacy OSP plugin directories under known host roots."""
    found = []
    for root in _legacy_roots(home):
        if not root.is_dir():
            continue
        for candidate in root.rglob(LEGACY_PLUGIN_NAME):
            if candidate.is_dir() and not candidate.is_symlink():
                found.append(candidate.resolve())
    return sorted(set(found))


def remove_legacy_plugins(paths, confirm=False) -> list:
    """Delete detected legacy plugin directories only after confirmation."""
    if not paths:
        return []
    if not confirm:
        raise InstallError(
            "REFUSED: legacy plugin copies found; review the absolute paths and "
            "rerun with --confirm-legacy-removal: "
            + ", ".join(str(path) for path in paths))
    roots = [root.resolve() for root in _legacy_roots() if root.exists()]
    removed = []
    for path in paths:
        resolved = Path(path).resolve()
        if resolved.name != LEGACY_PLUGIN_NAME:
            raise InstallError(f"REFUSED: not an OSP legacy plugin path: {resolved}")
        if resolved.is_symlink():
            raise InstallError(f"REFUSED: legacy plugin path is a symlink: {resolved}")
        if not any(resolved.is_relative_to(root) for root in roots):
            raise InstallError(
                f"REFUSED: legacy plugin path is outside the known roots: {resolved}")
        shutil.rmtree(resolved)
        removed.append(str(resolved))
    return removed


class InstallError(Exception):
    """A refusal the CLI shows and exits 1 on."""


def hook_command(repo=None) -> str:
    """Absolute hook invocation so a project's cwd cannot break it."""
    repo = Path(repo or ROOT).resolve()
    return f'python "{repo.as_posix()}/scripts/osp_hook.py"'


def read_version(repo=None) -> str:
    """Shipped constant first; pyproject is a fallback for source checkouts."""
    version_file = Path(repo or ROOT) / "scripts" / "version.py"
    try:
        for line in version_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("VERSION"):
                return line.split("=", 1)[1].strip().strip('"\'')
    except OSError:
        pass
    try:
        import tomllib

        data = tomllib.loads(
            (Path(repo or ROOT) / "pyproject.toml").read_text(encoding="utf-8"))
        return str(data.get("project", {}).get("version") or VERSION)
    except (OSError, ValueError):
        return VERSION


def _commands(node) -> list:
    found = []
    if isinstance(node, dict):
        if node.get("type") == "command" and isinstance(node.get("command"), str):
            found.append(node["command"])
        for value in node.values():
            found.extend(_commands(value))
    elif isinstance(node, list):
        for item in node:
            found.extend(_commands(item))
    return found


def _is_osp_command(command) -> bool:
    if not isinstance(command, str):
        return False
    text = command.strip()
    return text == "osp hook" or "osp_hook.py" in text


def _rewrite_hook_commands(node, command):
    if isinstance(node, dict):
        if node.get("type") == "command" and _is_osp_command(node.get("command")):
            node["command"] = command
        for value in node.values():
            _rewrite_hook_commands(value, command)
    elif isinstance(node, list):
        for item in node:
            _rewrite_hook_commands(item, command)
    return node


def merge_hooks(source, existing, command=None):
    """Keep user entries; rewrite stale OSP commands and add missing events."""
    command = command or HOOK_COMMAND
    if not isinstance(existing, dict):
        merged = json.loads(json.dumps(source))
        _rewrite_hook_commands(merged, command)
        return merged
    merged = json.loads(json.dumps(existing))
    merged.setdefault("version", source.get("version", 1))
    hooks = merged.setdefault("hooks", {})
    _rewrite_hook_commands(merged, command)
    for event, groups in source.get("hooks", {}).items():
        event_hooks = hooks.setdefault(event, [])
        if any(_is_osp_command(item) for item in _commands(event_hooks)):
            continue
        event_hooks.extend(json.loads(json.dumps(groups)))
    return merged


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _git_dir(target: Path):
    try:
        proc = subprocess.run(
            ["git", "-C", str(target), "rev-parse", "--git-dir"],
            capture_output=True, text=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    raw = proc.stdout.strip()
    return (target / raw).resolve() if not os.path.isabs(raw) else Path(raw)


def _merge_git_hook(path: Path, body: str) -> str:
    """Add or replace the managed Git-hook block, preserving other lines."""
    existing = ""
    if path.is_file():
        existing = path.read_text(encoding="utf-8")
    lines = []
    in_block = False
    for line in existing.splitlines():
        if line.strip() == GIT_START:
            in_block = True
            continue
        if line.strip() == GIT_END:
            in_block = False
            continue
        if not in_block:
            lines.append(line)
    if not lines or not lines[0].startswith("#!"):
        lines.insert(0, "#!/bin/sh")
    lines.extend(["", GIT_START, body, GIT_END, ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return path.as_posix()


def _remove_git_hook(path: Path) -> bool:
    if not path.is_file():
        return False
    lines = []
    in_block = False
    removed = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() == GIT_START:
            in_block = True
            removed = True
            continue
        if line.strip() == GIT_END:
            in_block = False
            continue
        if not in_block:
            lines.append(line)
    body = "\n".join(lines).strip()
    if body in ("", "#!/bin/sh"):
        path.unlink()
    else:
        path.write_text("\n".join(lines).rstrip() + "\n",
                        encoding="utf-8", newline="\n")
    return removed


def verify_hook(target: Path, repo: Path) -> dict:
    """Run the real hook from a foreign cwd with a SessionStart payload."""
    command = hook_command(repo)
    payload = json.dumps({"hook_event_name": "SessionStart", "cwd": str(target)})
    env = dict(os.environ)
    env["TRAE_PROJECT_DIR"] = str(target)
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run(
            command, shell=True, input=payload, text=True, capture_output=True,
            cwd=tmp, env=env, timeout=20,
        )
    ok = proc.returncode == 0 and "[OSP]" in (proc.stdout or "")
    return {
        "ok": ok,
        "exit": proc.returncode,
        "stdout": (proc.stdout or "").strip()[:300],
        "stderr": (proc.stderr or "").strip()[:300],
    }


def _normalize_agents(target: Path, agents) -> list:
    if agents is None or agents == "auto":
        found = [host for host in ALL_HOSTS if (target / HOST_DIRS[host]).exists()]
        return found or ["trae"]
    if agents == "all":
        return list(ALL_HOSTS)
    if isinstance(agents, str):
        agents = [part.strip() for part in agents.split(",") if part.strip()]
    normalized = []
    for host in agents:
        host = str(host).lower()
        if host not in ALL_HOSTS:
            raise InstallError(
                f"unknown agent {host!r}; choose from {', '.join(ALL_HOSTS)}")
        normalized.append(host)
    return normalized


def _merge_host_hooks(path: Path, kind: str, command: str):
    """Merge OSP hooks into a host config; return (config, had_osp_hooks)."""
    existing = _read_json(path)
    had_osp = any(_is_osp_command(item) for item in _commands(existing))
    if kind == "settings":
        merged = dict(existing) if isinstance(existing, dict) else {}
        current = merged.get("hooks") if isinstance(merged.get("hooks"), dict) else {}
        merged["hooks"] = merge_hooks(
            HOOK_TEMPLATE, {"hooks": current}, command)["hooks"]
    else:
        merged = merge_hooks(HOOK_TEMPLATE, existing, command)
    return merged, had_osp


def _write_user_hooks(repo: Path, selected: list, dry_run: bool, plan: dict) -> list:
    """Write user-level hooks only for hosts with a known user hook file."""
    home = Path.home()
    written = []
    for host in selected:
        if host == "trae":
            parents = [home / ".trae", home / ".trae-cn"]
            hits = [parent for parent in parents if parent.is_dir()]
            if not hits:
                plan["actions"].append(
                    "skip trae user hooks: neither ~/.trae nor ~/.trae-cn exists")
                continue
            for parent in hits:
                path = parent / "hooks.json"
                merged = merge_hooks(
                    HOOK_TEMPLATE, _read_json(path),
                    hook_command(repo) + " --user-scope")
                plan["actions"].append(
                    f"merge OSP user hooks into {path.as_posix()}")
                if not dry_run:
                    _write_json(path, merged)
                written.append(path.as_posix())
        elif host in PLUGIN_NATIVE_HOSTS:
            plan["actions"].append(
                f"skip {host}: plugin-native hooks; no user hook write")
        elif host in USER_ONLY_HOSTS:
            plan["actions"].append(f"skip {host}: no shell hook writer")
        else:
            plan["actions"].append(
                f"skip {host}: project-level hook host; use project scope")
    return written


def _user_manifest_path() -> Path:
    return Path.home() / ".osp" / "install.json"


def _write_user_manifest(repo: Path, selected: list, hook_paths: list) -> Path:
    """Record user-level managed hooks so uninstall can remove them."""
    path = _user_manifest_path()
    existing = _read_json(path)
    paths = []
    agents = []
    if isinstance(existing, dict):
        if isinstance(existing.get("user_hooks"), list):
            paths = [str(item) for item in existing["user_hooks"]
                     if str(item).strip()]
        if isinstance(existing.get("agents"), list):
            agents = [str(item) for item in existing["agents"]
                      if str(item).strip()]
    for item in hook_paths:
        if item not in paths:
            paths.append(item)
    for agent in selected:
        if agent not in agents:
            agents.append(agent)
    _write_json(path, {
        "version": read_version(repo),
        "osp_root": str(repo),
        "scope": "user",
        "agents": agents,
        "user_hooks": paths,
    })
    return path


def _strip_osp_hooks(path: Path, dry_run: bool) -> bool:
    """Remove only OSP command groups from a hook config; return whether found."""
    existing = _read_json(path)
    if not isinstance(existing, dict):
        return False
    merged = json.loads(json.dumps(existing))
    for event, groups in list(merged.get("hooks", {}).items()):
        kept = [group for group in groups
                if not any(_is_osp_command(item) for item in _commands(group))]
        if kept:
            merged["hooks"][event] = kept
        else:
            merged["hooks"].pop(event, None)
    if not dry_run:
        _write_json(path, merged)
    return True


def _pending_roles(source: Path, target: Path) -> list:
    """Role ids present in the checkout but missing from the target."""
    if not source.is_dir():
        return []
    return [
        role_dir.name
        for role_dir in sorted(source.iterdir())
        if role_dir.is_dir() and not (target / role_dir.name).exists()
    ]


def _seed_roles(source: Path, target: Path, worklog_root: Path) -> list:
    """Copy missing role packages; create empty worklogs under .osp/roles/."""
    if not source.is_dir():
        return []
    target.mkdir(parents=True, exist_ok=True)
    seeded = []
    for role_id in _pending_roles(source, target):
        role_dir = source / role_id
        dest = target / role_id
        dest.mkdir()
        for name in ROLE_FILES:
            file = role_dir / name
            if file.is_file():
                shutil.copy2(file, dest / name)
        log_dir = worklog_root / role_id
        log_dir.mkdir(parents=True, exist_ok=True)
        (log_dir / "worklog.jsonl").write_text("", encoding="utf-8")
        seeded.append(role_id)
    return seeded


def install(target, repo=None, dry_run=False, hooks=True, git_hooks=True,
            seed_roles=False, scope="project", agents=None,
            user_hooks=False, remove_legacy_plugin=False,
            confirm_legacy_removal=False) -> dict:
    repo = Path(repo or ROOT).resolve()
    target = Path(target).expanduser().resolve()
    if not target.is_dir():
        raise InstallError(f"target is not a directory: {target}")
    if scope not in ("project", "user"):
        raise InstallError("scope must be 'project' or 'user'")
    selected = _normalize_agents(target, agents)
    plan = {"target": str(target), "repo": str(repo), "scope": scope,
            "agents": selected, "actions": [], "git_hooks": [],
            "dry_run": bool(dry_run)}

    legacy = detect_legacy_plugins()
    plan["legacy_plugins"] = [str(path) for path in legacy]
    if legacy:
        plan["actions"].append(
            "legacy plugin copies found: "
            + ", ".join(str(path) for path in legacy))
    if remove_legacy_plugin:
        if dry_run:
            plan["removed_legacy"] = []
            plan["actions"].append("dry-run: legacy plugin removal not performed")
        else:
            plan["removed_legacy"] = remove_legacy_plugins(
                legacy, confirm_legacy_removal)
    elif not legacy:
        plan["actions"].append("no legacy plugin copies found")

    if scope == "user":
        if not user_hooks:
            plan["actions"].append(
                "user scope: no project writes; pass --user-hooks to write "
                "user-level hook configs")
            plan["user_hooks"] = []
            return plan
        written = _write_user_hooks(repo, selected, dry_run, plan)
        plan["user_hooks"] = written
        if written and not dry_run:
            manifest = _write_user_manifest(repo, selected, written)
            plan["user_manifest"] = manifest.as_posix()
        plan["actions"].append(
            "user scope: no project state or Git hooks written")
        return plan

    explicit = agents not in (None, "auto", "all")
    for host in selected:
        if host in USER_ONLY_HOSTS:
            if explicit:
                raise InstallError(
                    f"REFUSED: {host} is user-only; project scope is not supported")
            plan["actions"].append(
                f"skip {host}: user-only host, no project-level install")

    if seed_roles:
        source_roles = repo / "roles"
        target_roles = target / "roles"
        worklog_roles = target / ".osp" / "roles"
        pending = _pending_roles(source_roles, target_roles)
        plan["actions"].append(
            "seed missing role packages under roles/ and empty worklogs "
            "under .osp/roles/ (%d)" % len(pending))
        plan["seeded_roles"] = pending
        if not dry_run:
            _seed_roles(source_roles, target_roles, worklog_roles)

    hook_paths = []
    if hooks:
        command = hook_command(repo)
        for host in selected:
            if host in USER_ONLY_HOSTS:
                continue
            if host in PLUGIN_NATIVE_HOSTS:
                plan["actions"].append(
                    f"skip {host}: plugin-native hooks; no duplicate project config")
                continue
            spec = INSTALLER_HOSTS[host]
            path = target / spec["path"]
            merged, had_osp = _merge_host_hooks(path, spec["kind"], command)
            plan["actions"].append(
                f"{'refresh' if had_osp else 'merge'} OSP hooks into {path.as_posix()}")
            if not dry_run:
                if path.is_file():
                    backup = path.with_name(
                        f"{path.name}.bak-{__import__('datetime').datetime.now():%Y%m%d%H%M%S}")
                    shutil.copy2(path, backup)
                _write_json(path, merged)
            hook_paths.append(path.as_posix())

    git_dir = _git_dir(target) if git_hooks else None
    if git_hooks and git_dir is None:
        plan["actions"].append("skip Git hooks: target is not a Git repository")
    for name, body in GIT_HOOKS.items():
        if not git_dir:
            break
        hook_path = git_dir / "hooks" / name
        plan["git_hooks"].append(hook_path.as_posix())
        plan["actions"].append(f"install Git {name} hook")
        if not dry_run:
            _merge_git_hook(hook_path, body.format(repo=repo.as_posix()))

    config_path = target / ".osp" / "config.json"
    manifest_path = target / ".osp" / "install.json"
    plan["actions"].append(f"write {config_path.as_posix()}")
    plan["actions"].append(f"write {manifest_path.as_posix()}")
    if not dry_run:
        _write_json(config_path, {
            "version": read_version(repo),
            "osp_root": str(repo),
            "project_id": target.name,
            "scope": scope,
        })
        _write_json(manifest_path, {
            "version": read_version(repo),
            "osp_root": str(repo),
            "scope": scope,
            "agents": selected,
            "hooks": hook_paths,
            "plugin_native": sorted(set(selected) & PLUGIN_NATIVE_HOSTS),
            "git_hooks": plan["git_hooks"],
        })

    if not dry_run and hooks and hook_paths:
        verification = verify_hook(target, repo)
        plan["verification"] = verification
        if not verification["ok"]:
            raise InstallError(
                "hook verification failed; re-open the host so it reloads "
                f"its hook config (exit {verification['exit']}): "
                f"{verification['stderr'] or verification['stdout']}")
    return plan


def uninstall(target, repo=None, dry_run=False) -> dict:
    repo = Path(repo or ROOT).resolve()
    target = Path(target).expanduser().resolve()
    removed = []
    manifest = _read_json(target / ".osp" / "install.json")
    raw_paths = manifest.get("hooks") if isinstance(manifest, dict) else None
    hook_paths = (raw_paths if isinstance(raw_paths, list) and raw_paths
                  else [(target / ".trae" / "hooks.json").as_posix()])
    user_manifest = _user_manifest_path()
    user_data = _read_json(user_manifest)
    user_paths = (user_data.get("user_hooks")
                  if isinstance(user_data, dict) else None)
    if not isinstance(user_paths, list):
        user_paths = []

    paths = []
    seen = set()
    for raw in list(hook_paths) + list(user_paths):
        text = str(raw).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        paths.append(Path(text))
    for path in paths:
        if _strip_osp_hooks(path, dry_run):
            removed.append(path.as_posix())
    if user_paths and user_manifest.is_file():
        removed.append(user_manifest.as_posix())
        if not dry_run:
            user_manifest.unlink(missing_ok=True)

    git_dir = _git_dir(target)
    if git_dir:
        for name in GIT_HOOKS:
            path = git_dir / "hooks" / name
            if _remove_git_hook(path):
                removed.append(path.as_posix())
    for name in ("config.json", "install.json"):
        path = target / ".osp" / name
        if path.is_file():
            if not dry_run:
                path.unlink()
            removed.append(path.as_posix())
    return {"target": str(target), "repo": str(repo), "removed": removed,
            "dry_run": bool(dry_run)}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_install",
        description="Wire OSP hooks and the Git commit gate into a project.")
    parser.add_argument("--target", required=True)
    parser.add_argument("--repo", default=str(ROOT))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--scope", choices=("project", "user"), default="project")
    parser.add_argument("--agents", default="auto",
                        help="auto | all | comma-separated host ids")
    parser.add_argument("--user-hooks", action="store_true")
    parser.add_argument("--no-hooks", action="store_true")
    parser.add_argument("--no-git-hook", action="store_true")
    parser.add_argument("--seed-roles", action="store_true", default=False)
    parser.add_argument("--no-seed-roles", dest="seed_roles", action="store_false")
    parser.add_argument("--remove-legacy-plugin", action="store_true")
    parser.add_argument("--confirm-legacy-removal", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        result = uninstall(args.target, args.repo, args.dry_run) if args.uninstall else install(
            args.target, args.repo, args.dry_run, hooks=not args.no_hooks,
            git_hooks=not args.no_git_hook, seed_roles=args.seed_roles,
            scope=args.scope, agents=args.agents, user_hooks=args.user_hooks,
            remove_legacy_plugin=args.remove_legacy_plugin,
            confirm_legacy_removal=args.confirm_legacy_removal)
    except InstallError as exc:
        print(f"osp_install: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for action in result.get("actions", []):
            print(f"- {action}")
        for path in result.get("removed", []):
            print(f"- removed {path}")
        verification = result.get("verification")
        if verification:
            print(f"- hook verification: {'PASS' if verification['ok'] else 'FAIL'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
