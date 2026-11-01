#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Install the OSP machine runtime and wire a project to it.

The runtime holds the code and the Python environment; the project holds only
the hook wiring, the config, the installer manifest, and the marked
``.gitignore`` block. The agent plugin is installed at user level. Standard
library only: argument arrays, no shell strings except the one literal hook
verification, no git.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.version import VERSION as SHIPPED_VERSION  # noqa: E402

AGENTS = ("trae",)
DEFAULT_AGENT = "trae"
DEFAULT_PORT = 6677
RUNTIME_DIRS = (
    "server",
    "console/dist",
    "skills",
    "roles",
    "rules",
    "templates",
    "scripts",
    "cli",
)
GITIGNORE_START = "# >>> OSP machine runtime (managed by scripts/osp_install.py)"
GITIGNORE_END = "# <<< OSP machine runtime"
GITIGNORE_LINES = [
    ".osp/roles.db",
    ".osp/roles.db-wal",
    ".osp/roles.db-shm",
    ".osp/role-server.pid",
    ".osp/role-server.log",
    ".osp/config.json",
    ".osp/install.json",
]
HOOK_COMMAND = "osp hook"
HOOK_MATCHER = "Write|Edit|Replace|Apply|FileEdit|FileWrite|Save"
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
VERIFY_TIMEOUT = 15


class InstallError(Exception):
    """A refusal the CLI must show and exit 1 on."""


class Plan:
    """Collect actions and installed files; skip every write in dry-run mode."""

    def __init__(self, base, dry_run=False):
        self.base = Path(base)
        self.dry_run = dry_run
        self.actions = []
        self.files = []
        self.kept = []

    def note(self, text):
        self.actions.append(text)

    def record(self, path):
        """List a written path relative to the project root (manifest/uninstall)."""
        try:
            self.files.append(Path(path).relative_to(self.base).as_posix())
        except ValueError:
            pass

    def copy_tree(self, source, destination, force=False, record=False):
        source = Path(source)
        destination = Path(destination)
        for path in sorted(source.rglob("*")):
            if _skip(path):
                continue
            target = destination / path.relative_to(source)
            if path.is_dir():
                if not self.dry_run:
                    target.mkdir(parents=True, exist_ok=True)
                continue
            self.copy_file(path, target, force=force, record=record)

    def copy_file(self, source, target, force=False, record=False):
        source = Path(source)
        target = Path(target)
        if target.exists() and not force:
            self.kept.append(_relative(target, self.base))
            self.note(f"keep existing {target}")
            return
        self.note(f"copy {source} -> {target}")
        if not self.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        if record:
            self.record(target)

    def write_json(self, target, data):
        target = Path(target)
        self.note(f"write {target}")
        if self.dry_run:
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = target.with_suffix(target.suffix + ".tmp")
        temp.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        os.replace(temp, target)

    def append_gitignore(self, path):
        path = Path(path)
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if GITIGNORE_START in text:
            self.note(f"keep gitignore block in {path}")
            return
        self.note(f"append gitignore block to {path}")
        if self.dry_run:
            return
        block = "\n".join([GITIGNORE_START, *GITIGNORE_LINES, GITIGNORE_END]) + "\n"
        prefix = "" if not text or text.endswith("\n") else "\n"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(prefix + block)


def repo_root() -> Path:
    """The repository this installer ships from."""
    return Path(__file__).resolve().parents[1]


def default_runtime_dir() -> Path:
    """%LOCALAPPDATA%/osp on Windows, ~/.local/share/osp elsewhere."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
    else:
        base = Path.home() / ".local" / "share"
    return Path(base) / "osp"


def venv_python(venv: Path) -> Path:
    """The interpreter inside a virtual environment."""
    if os.name == "nt":
        return Path(venv) / "Scripts" / "python.exe"
    return Path(venv) / "bin" / "python"


def resolve_python(value) -> str:
    """Absolute interpreter path; a relative one is resolved when it exists."""
    if not value:
        return sys.executable
    path = Path(value).expanduser()
    if path.is_absolute():
        return str(path)
    if path.exists():
        return str(path.resolve())
    return shutil.which(value) or str(value)


def read_version(repo: Path) -> str:
    """Resolve the version: pyproject.toml, then the shipped constant, then runtime.json."""
    path = Path(repo) / "pyproject.toml"
    if path.is_file():
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            version = data.get("project", {}).get("version")
            if version:
                return str(version)
        except (OSError, ValueError):
            pass
    if SHIPPED_VERSION:
        return str(SHIPPED_VERSION)
    runtime = _read_json(Path(repo) / "runtime.json")
    if runtime and runtime.get("version"):
        return str(runtime["version"])
    return "0.0.0"


def _skip(path: Path) -> bool:
    if path.name.endswith(".pyc") or path.name.endswith(".tmp"):
        return True
    return any(part == "__pycache__" for part in path.parts)


def _relative(path: Path, base: Path) -> str:
    try:
        return Path(path).relative_to(base).as_posix()
    except ValueError:
        return str(path)


def _read_json(path: Path):
    if not Path(path).is_file():
        return None
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError):
        return None


def _writable(directory: Path) -> bool:
    probe = Path(directory)
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    return os.access(probe, os.W_OK)


def _commands(node) -> list:
    """Every command string inside a hooks structure."""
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


def hook_command(target=None) -> str:
    """The deployed hook invocation: the runtime verb resolved from PATH."""
    return HOOK_COMMAND


def _is_osp_command(command) -> bool:
    if not isinstance(command, str):
        return False
    text = command.strip()
    return text == HOOK_COMMAND or "osp_hook.py" in text


def _rewrite_hook_commands(node, command):
    """Rewrite every OSP command hook (legacy script or verb) in place."""
    if isinstance(node, dict):
        if node.get("type") == "command" and _is_osp_command(node.get("command")):
            node["command"] = command
        for value in node.values():
            _rewrite_hook_commands(value, command)
    elif isinstance(node, list):
        for item in node:
            _rewrite_hook_commands(item, command)
    return node


def merge_hooks(source: dict, existing, command=None) -> dict:
    """Keep user entries; rewrite stale OSP commands and add missing events.

    An existing OSP command is rewritten to ``command`` in place; the template
    group is appended only for an event that has no OSP command yet.
    """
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


def _cleanup_legacy(plan: Plan, target: Path) -> list:
    """Remove project files the previous manifest managed; never touch roles/."""
    old = _read_json(Path(target) / ".osp" / "install.json")
    removed = []
    if not isinstance(old, dict):
        return removed
    for name in old.get("files", []) or []:
        relative = Path(str(name))
        if relative.is_absolute() or ".." in relative.parts:
            continue
        if not relative.parts:
            continue
        if relative.parts[0] not in (".trae", "scripts"):
            continue
        if relative.as_posix() == ".trae/hooks.json":
            continue
        path = Path(target) / relative
        if not path.is_file():
            continue
        plan.note(f"remove legacy {path}")
        if not plan.dry_run:
            path.unlink()
            _prune_empty(path.parent, Path(target))
        removed.append(relative.as_posix())
    return sorted(set(removed))


def _prune_empty(directory: Path, stop: Path) -> None:
    """Remove empty parent directories up to (but not including) the root."""
    current = Path(directory)
    stop = Path(stop)
    while current != stop and current != current.parent:
        try:
            current.rmdir()
        except OSError:
            return
        current = current.parent


def _registry_module(repo: Path):
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    from server import config, projects

    return config, projects


def register_project(repo: Path, runtime: Path, target: Path, dry_run: bool) -> dict:
    """Register the target in ``<runtime>/projects.json``; no server restart."""
    config, projects = _registry_module(repo)
    data = config.load_registry(runtime)
    for entry in data["projects"]:
        if Path(entry["root"]).resolve() == target:
            return dict(entry)
    if dry_run:
        taken = {entry["id"] for entry in data["projects"]}
        base = projects.slugify(target.name)
        project_id = base
        suffix = 2
        while project_id in taken:
            project_id = f"{base}-{suffix}"
            suffix += 1
        return {"id": project_id, "name": target.name, "root": str(target)}
    return projects.ProjectRegistry(runtime).register(target)


def verify_hook(target) -> dict:
    """Run the literal ``osp hook`` from a temp cwd with a SessionStart payload."""
    command = hook_command()
    if not shutil.which("osp"):
        return {
            "ok": False,
            "command": command,
            "message": (
                "osp is not resolvable on PATH; reopen the terminal/Trae and "
                "rerun 'osp install', or pass --no-hooks"
            ),
        }
    checked_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    with tempfile.TemporaryDirectory() as temp:
        payload = json.dumps(
            {
                "hook_event_name": "SessionStart",
                "session_id": "osp-install-verify",
                "cwd": temp,
            }
        )
        env = os.environ.copy()
        env["TRAE_PROJECT_DIR"] = str(target)
        try:
            completed = subprocess.run(
                command,
                shell=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                input=payload,
                capture_output=True,
                cwd=temp,
                env=env,
                timeout=VERIFY_TIMEOUT,
            )
        except (OSError, subprocess.SubprocessError) as error:
            return {
                "ok": False,
                "command": command,
                "checked_at": checked_at,
                "returncode": None,
                "message": f"`{command}` did not run: {error}",
            }
    stdout = completed.stdout or ""
    ok = completed.returncode == 0 and "[OSP]" in stdout
    result = {
        "command": command,
        "ok": ok,
        "checked_at": checked_at,
        "returncode": completed.returncode,
    }
    if not ok:
        excerpt = stdout.strip() + (completed.stderr or "").strip()
        result["message"] = (
            f"`{command}` failed from a temp cwd (exit {completed.returncode}); "
            f"{excerpt[:300]}"
        )
    return result


def install(
    target,
    runtime_dir,
    port=None,
    python=None,
    agent=DEFAULT_AGENT,
    agent_home=None,
    agent_plugin=True,
    venv=True,
    hooks=True,
    force=False,
    upgrade=False,
    dry_run=False,
    repo=None,
):
    """Copy the runtime, wire the project, install the plugin, verify the hook."""
    repo = Path(repo or repo_root()).resolve()
    target = Path(target).expanduser().resolve()
    runtime = Path(runtime_dir).expanduser().resolve()
    python = resolve_python(python)

    if agent not in AGENTS:
        raise InstallError(
            f"agent not implemented: {agent} (available: {', '.join(AGENTS)})"
        )
    if not target.is_dir():
        raise InstallError(f"target is not a directory: {target}")
    if runtime.exists() and not _writable(runtime):
        raise InstallError(f"runtime directory is not writable: {runtime}")

    plan = Plan(target, dry_run)
    version = read_version(repo)
    if upgrade:
        plan.note(f"upgrade runtime {runtime} to version {version}")

    if not (target / ".git").exists():
        plan.note("warning: target is not a git repository")

    # 1. Runtime copy.
    for name in RUNTIME_DIRS:
        source = repo / name
        if not source.is_dir():
            raise InstallError(f"missing runtime source: {source}")
        plan.copy_tree(source, runtime / name, force=force or upgrade)

    # 2. Environment.
    if venv:
        environment = runtime / ".venv"
        interpreter = venv_python(environment)
        if interpreter.exists():
            plan.note(f"keep environment {environment}")
            python = str(interpreter)
        else:
            plan.note(f"create environment {environment} with {python}")
            if not dry_run:
                runtime.mkdir(parents=True, exist_ok=True)
                subprocess.run([python, "-m", "venv", str(environment)], check=True)
                subprocess.run(
                    [
                        str(interpreter),
                        "-m",
                        "pip",
                        "install",
                        "fastapi>=0.115",
                        "uvicorn>=0.32",
                    ],
                    check=True,
                )
            python = str(interpreter)

    existing_runtime = _read_json(runtime / "runtime.json") or {}
    chosen_port = port or existing_runtime.get("port") or DEFAULT_PORT
    plan.write_json(
        runtime / "runtime.json",
        {"version": version, "port": int(chosen_port), "python": python},
    )

    # 3. Remove project files the previous installer managed (roles/ is user data).
    removed = _cleanup_legacy(plan, target)

    # 4. Hooks: literal `osp hook`, user entries kept, existing file backed up.
    hook_verify = {"skipped": True}
    if hooks:
        target_hooks = target / ".trae" / "hooks.json"
        if target_hooks.is_file() and not dry_run:
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            backup = target_hooks.with_name(f"hooks.json.bak-{stamp}")
            plan.note(f"back up {target_hooks} -> {backup}")
            shutil.copy2(target_hooks, backup)
        merged = merge_hooks(
            HOOK_TEMPLATE, _read_json(target_hooks), command=HOOK_COMMAND
        )
        plan.write_json(target_hooks, merged)
        plan.record(target_hooks)

    # 5. Marked .gitignore block.
    plan.append_gitignore(target / ".gitignore")

    # 6. Config and registry.
    entry = register_project(repo, runtime, target, dry_run)
    plan.write_json(
        target / ".osp" / "config.json",
        {"project_id": entry["id"], "runtime_dir": str(runtime)},
    )

    # 7. User-level agent plugin at <agent-home>/<name>/<version>.
    agent_plugin_report = False
    if agent_plugin:
        if dry_run:
            plan.note(f"would build and install agent plugin {agent} {version}")
            agent_plugin_report = {"agent": agent, "version": version, "path": None}
        else:
            installed_path = _install_agent_plugin(repo, version, agent, agent_home)
            plan.note(f"install agent plugin {agent} {version} -> {installed_path}")
            agent_plugin_report = {
                "agent": agent,
                "version": version,
                "path": str(installed_path),
            }

    # 8. Post-deploy hook verification (never a silent pass).
    if hooks and not dry_run:
        hook_verify = verify_hook(target)
    elif hooks and dry_run:
        plan.note(f"would verify '{HOOK_COMMAND}'")

    # 9. Manifest first, then fail loudly when the hook cannot run.
    manifest = {
        "agent": agent,
        "version": version,
        "runtime_dir": str(runtime),
        "installed_at": datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(),
        "files": sorted(set(plan.files)),
        "agent_plugin": agent_plugin_report,
        "hook_verify": hook_verify,
    }
    plan.write_json(target / ".osp" / "install.json", manifest)

    if hooks and not dry_run and not hook_verify.get("ok"):
        raise InstallError(hook_verify.get("message") or "hook verification failed")

    return {
        "actions": plan.actions,
        "files": manifest["files"],
        "kept": sorted(set(plan.kept)),
        "removed": removed,
        "project": entry,
        "runtime": str(runtime),
        "version": version,
        "port": int(chosen_port),
        "python": python,
        "agent": agent,
        "agent_plugin": agent_plugin_report,
        "hook_verify": hook_verify,
        "dry_run": dry_run,
    }


def _install_agent_plugin(repo: Path, version: str, agent: str, agent_home) -> Path:
    """Build the portable package and install it into the agent plugin registry."""
    from scripts import osp_package

    with tempfile.TemporaryDirectory() as temp:
        summary = osp_package.build(
            Path(temp) / "package", version=version, repo=repo
        )
        if agent_home:
            root = Path(agent_home).expanduser().resolve()
        else:
            try:
                root = osp_package.default_install_root()
            except osp_package.PackageError as error:
                raise InstallError(str(error)) from error
        return osp_package.install(summary["out"], root, version=version)


def uninstall(target, repo=None, dry_run=False):
    """Remove only the manifest-listed files; project data stays put."""
    target = Path(target).expanduser().resolve()
    manifest_path = target / ".osp" / "install.json"
    if not manifest_path.is_file():
        raise InstallError(f"no installer manifest at {manifest_path}")
    manifest = _read_json(manifest_path) or {}
    plan = Plan(target, dry_run)

    for name in manifest.get("files", []):
        path = target / name
        if path.is_file():
            plan.note(f"remove {path}")
            if not dry_run:
                path.unlink()

    config_path = target / ".osp" / "config.json"
    config_data = _read_json(config_path) or {}
    if config_path.is_file():
        plan.note(f"remove {config_path}")
        if not dry_run:
            config_path.unlink()

    runtime = manifest.get("runtime_dir") or config_data.get("runtime_dir")
    project_id = config_data.get("project_id")
    if runtime and project_id:
        plan.note(f"unregister project {project_id} from {runtime}")
        if not dry_run:
            _config, projects = _registry_module(Path(repo or repo_root()))
            projects.ProjectRegistry(runtime).remove(project_id)

    return {"actions": plan.actions, "project_id": project_id, "dry_run": dry_run}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Install the OSP machine runtime and wire a project to it."
    )
    parser.add_argument("--target", default=os.getcwd())
    parser.add_argument("--runtime-dir", default=str(default_runtime_dir()))
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--agent", default=DEFAULT_AGENT)
    parser.add_argument("--agent-home", default=None)
    parser.add_argument("--no-agent-plugin", action="store_true")
    parser.add_argument("--no-venv", action="store_true")
    parser.add_argument("--no-hooks", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--upgrade", action="store_true")
    parser.add_argument("--uninstall-project", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.agent not in AGENTS:
        message = (
            f"agent not implemented: {args.agent} "
            f"(available: {', '.join(AGENTS)})"
        )
        print(message, file=sys.stderr)
        if args.json:
            print(json.dumps({"error": message}, ensure_ascii=False))
        return 2

    try:
        if args.uninstall_project:
            result = uninstall(args.target, dry_run=args.dry_run)
        else:
            result = install(
                target=args.target,
                runtime_dir=args.runtime_dir,
                port=args.port,
                python=args.python,
                agent=args.agent,
                agent_home=args.agent_home,
                agent_plugin=not args.no_agent_plugin,
                venv=not args.no_venv,
                hooks=not args.no_hooks,
                force=args.force,
                upgrade=args.upgrade,
                dry_run=args.dry_run,
            )
    except (InstallError, subprocess.CalledProcessError) as error:
        print(f"install failed: {error}", file=sys.stderr)
        if args.json:
            print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for action in result.get("actions", []):
            print(action)
        if result.get("runtime"):
            project = result.get("project") or {}
            print(
                f"project {project.get('id', '?')} -> {result['runtime']} "
                f"(port {result['port']})"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
