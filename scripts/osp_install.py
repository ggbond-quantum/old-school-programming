#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Wire an OSP project without a server, database, or runtime daemon.

The installer is intentionally small:

- merge OSP entries into ``.trae/hooks.json`` (absolute hook path, backup kept);
- install ``pre-commit`` / ``commit-msg`` / ``post-commit`` Git hooks that call
  ``scripts/osp_commit_gate.py``;
- write ``.osp/config.json`` and ``.osp/install.json``;
- optionally seed ``roles/`` when the project has none.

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


def install(target, repo=None, dry_run=False, hooks=True, git_hooks=True,
            seed_roles=True) -> dict:
    repo = Path(repo or ROOT).resolve()
    target = Path(target).expanduser().resolve()
    if not target.is_dir():
        raise InstallError(f"target is not a directory: {target}")
    plan = {"target": str(target), "repo": str(repo), "actions": [],
            "git_hooks": [], "dry_run": bool(dry_run)}

    if seed_roles and not (target / "roles").is_dir():
        plan["actions"].append("seed roles/ from the OSP checkout")
        if not dry_run:
            shutil.copytree(repo / "roles", target / "roles")

    command = hook_command(repo)
    if hooks:
        path = target / ".trae" / "hooks.json"
        existing = _read_json(path)
        merged = merge_hooks(HOOK_TEMPLATE, existing, command)
        plan["actions"].append(f"merge OSP hooks into {path.as_posix()}")
        if not dry_run:
            if path.is_file():
                backup = path.with_name(
                    f"hooks.json.bak-{__import__('datetime').datetime.now():%Y%m%d%H%M%S}")
                shutil.copy2(path, backup)
            _write_json(path, merged)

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
        })
        _write_json(manifest_path, {
            "version": read_version(repo),
            "osp_root": str(repo),
            "hooks": [str(target / ".trae" / "hooks.json")] if hooks else [],
            "git_hooks": plan["git_hooks"],
        })

    if not dry_run and hooks:
        verification = verify_hook(target, repo)
        plan["verification"] = verification
        if not verification["ok"]:
            raise InstallError(
                "hook verification failed; re-open the host so it reloads "
                f".trae/hooks.json (exit {verification['exit']}): "
                f"{verification['stderr'] or verification['stdout']}")
    return plan


def uninstall(target, repo=None, dry_run=False) -> dict:
    repo = Path(repo or ROOT).resolve()
    target = Path(target).expanduser().resolve()
    removed = []
    hooks_path = target / ".trae" / "hooks.json"
    existing = _read_json(hooks_path)
    if isinstance(existing, dict):
        merged = json.loads(json.dumps(existing))
        for event, groups in list(merged.get("hooks", {}).items()):
            kept = [group for group in groups
                    if not any(_is_osp_command(item) for item in _commands(group))]
            if kept:
                merged["hooks"][event] = kept
            else:
                merged["hooks"].pop(event, None)
        if not dry_run:
            _write_json(hooks_path, merged)
        removed.append(hooks_path.as_posix())

    git_dir = _git_dir(target)
    if git_dir:
        for name in GIT_HOOKS:
            path = git_dir / "hooks" / name
            if _remove_git_hook(path):
                removed.append(path.as_posix())
            elif not dry_run and path.is_file():
                pass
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
    parser.add_argument("--no-hooks", action="store_true")
    parser.add_argument("--no-git-hook", action="store_true")
    parser.add_argument("--no-seed-roles", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        result = uninstall(args.target, args.repo, args.dry_run) if args.uninstall else install(
            args.target, args.repo, args.dry_run, hooks=not args.no_hooks,
            git_hooks=not args.no_git_hook, seed_roles=not args.no_seed_roles)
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
