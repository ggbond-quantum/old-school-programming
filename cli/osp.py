#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp — the umbrella CLI for an installed OSP machine runtime (M6).

Standard library only. Native verbs talk to the local role server; the
roleloader-backed verbs are delegated to the bundled ``node.exe`` and
``scripts/roleloader.mjs``. The install root is resolved from this file, so
``osp`` works from any working directory.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

INSTALL_ROOT = Path(__file__).resolve().parents[1]
if str(INSTALL_ROOT) not in sys.path:
    sys.path.insert(0, str(INSTALL_ROOT))

from scripts import osp_install, osp_setup  # noqa: E402

DEFAULT_PORT = 6677
DELEGATED = {
    "roles": "list",
    "board": "board",
    "board-add": "board-add",
    "board-move": "board-move",
    "request": "request",
    "requests": "requests",
    "approve": "approve",
    "reject": "reject",
    "log": "log",
    "sync": "sync",
    "load": "load",
    "new": "new",
    "role-rename": "rename-role",
}

SCRIPT_VERBS = {
    "init": "osp_init.py",
    "graph": "osp_graph.py",
    "eval": "osp_eval.py",
    "bootstrap": "osp_bootstrap.py",
}


def usage() -> None:
    print(
        """osp — OSP umbrella CLI

  osp install <project> [--name N] [--agent trae] [--agent-home DIR]
                      [--no-agent-plugin] [--no-hooks] [--dry-run]
                                    wire a project into the machine runtime
  osp version                       print the shipped OSP version
  osp hook                          run the hook dispatcher (JSON on stdin)
  osp serve [--foreground] [--data <dir>] [--port N]
                                    start the server; --foreground keeps it in
                                    this terminal; --data makes that project
                                    directory the default data root
  osp status                        print mode, port, and project count
  osp stop                          shut the role server down
  osp projects                      list registered projects
  osp uninstall [--yes]             remove this install, its PATH entry, and key
  osp init|graph|eval|bootstrap [--flags]
                                    run the bundled local analysis scripts
  osp roles|board|board-add|board-move|request|requests|
      approve|reject|log|sync|load|new|role-rename ...
                                    delegate to the bundled roleloader.mjs
  osp role-rename <old> <new> [--project <id|path>] [--dry-run] [--yes]
                                    migrate a project role id, its ledger, logs,
                                    and requests in one transaction
  osp help                          this message"""
    )


def _runtime() -> dict:
    path = INSTALL_ROOT / "runtime.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _port() -> int:
    return int(_runtime().get("port") or DEFAULT_PORT)


def _node() -> Path:
    windows = INSTALL_ROOT / "bin" / "node.exe"
    if windows.is_file() or os.name == "nt":
        return windows
    return INSTALL_ROOT / "bin" / "node"


def _roleloader() -> Path:
    return INSTALL_ROOT / "scripts" / "roleloader.mjs"


def http_json(path, method="GET", body=None, port=None):
    """Call the local role server and return the parsed JSON body."""
    port = port or _port()
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=data,
        method=method,
    )
    if data is not None:
        request.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def _healthy(port) -> bool:
    try:
        return http_json("/api/health", port=port).get("status") == "ok"
    except Exception:
        return False


def _wait_for_health(port, timeout=45.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if _healthy(port):
            return True
        time.sleep(0.3)
    return False


def _wait_for_down(port, timeout=5.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not _healthy(port):
            return True
        time.sleep(0.3)
    return False


def _base(port) -> str:
    return f"http://127.0.0.1:{port}"


def cmd_version(argv) -> int:
    print(f"OSP {osp_install.read_version(INSTALL_ROOT)}")
    return 0


def cmd_install(argv) -> int:
    parser = argparse.ArgumentParser(prog="osp install")
    parser.add_argument("project")
    parser.add_argument("--name", default=None)
    parser.add_argument("--agent", default=osp_install.DEFAULT_AGENT)
    parser.add_argument("--agent-home", default=None)
    parser.add_argument("--no-agent-plugin", action="store_true")
    parser.add_argument("--no-hooks", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if args.agent not in osp_install.AGENTS:
        print(
            f"agent not implemented: {args.agent} "
            f"(available: {', '.join(osp_install.AGENTS)})",
            file=sys.stderr,
        )
        return 2

    target = str(Path(args.project).expanduser().resolve())
    try:
        report = osp_setup.wire_project(
            str(INSTALL_ROOT),
            target,
            agent=args.agent,
            agent_home=args.agent_home,
            agent_plugin=not args.no_agent_plugin,
            hooks=not args.no_hooks,
            dry_run=args.dry_run,
        )
    except osp_install.InstallError as error:
        print(f"install failed: {error}", file=sys.stderr)
        return 1
    project_id = report.get("project_id") or (report.get("project") or {}).get("id")

    if args.name and project_id and not args.dry_run:
        _rename_project(project_id, args.name)

    print(f"project {project_id} -> {target}")
    return 0


def cmd_hook(argv) -> int:
    """Run the runtime hook dispatcher; it always exits 0."""
    from server import hooks

    return hooks.main()


def _rename_project(project_id, name) -> None:
    """Update the registry display name; the project root is never touched."""
    from server import config

    data = config.load_registry(INSTALL_ROOT)
    changed = False
    for entry in data["projects"]:
        if entry["id"] == project_id:
            entry["name"] = name
            changed = True
    if changed:
        config.save_registry(INSTALL_ROOT, data)


def _register_data(data: Path) -> str:
    """Register a project/data directory and return its project id."""
    from server.projects import ProjectRegistry

    return ProjectRegistry(INSTALL_ROOT).register(data)["id"]


def cmd_serve(argv) -> int:
    parser = argparse.ArgumentParser(prog="osp serve")
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument(
        "--data",
        default=None,
        help="project/data directory served as the default project",
    )
    parser.add_argument(
        "--foreground",
        action="store_true",
        help="run the server in this terminal instead of detaching",
    )
    args = parser.parse_args(argv)
    port = args.port or _port()

    project_id = None
    if args.data:
        data = Path(args.data).expanduser().resolve()
        if not data.is_dir():
            print(f"data directory does not exist: {data}", file=sys.stderr)
            return 1
        project_id = _register_data(data)

    if _healthy(port):
        suffix = f"; project {project_id}" if project_id else ""
        print(f"role server already running at {_base(port)}{suffix}")
        return 0

    interpreter = osp_setup.venv_python(INSTALL_ROOT)
    if not interpreter.is_file():
        print(f"missing environment interpreter: {interpreter}", file=sys.stderr)
        return 1

    env = os.environ.copy()
    env["OSP_RUNTIME_DIR"] = str(INSTALL_ROOT)
    env["OSP_ROLE_PORT"] = str(port)
    if project_id:
        env["OSP_PROJECT"] = project_id

    if args.foreground:
        print(
            f"role server starting in the foreground at {_base(port)}; "
            "press Ctrl+C to stop, or run 'osp stop' from another terminal"
        )
        try:
            completed = subprocess.run(
                [str(interpreter), "-m", "server"],
                cwd=str(INSTALL_ROOT),
                env=env,
                stdin=subprocess.DEVNULL,
                close_fds=True,
            )
        except KeyboardInterrupt:
            return 0
        return completed.returncode

    log_path = INSTALL_ROOT / ".osp" / "role-server.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(
        subprocess, "CREATE_NEW_PROCESS_GROUP", 0
    )
    with log_path.open("a", encoding="utf-8") as log:
        child = subprocess.Popen(
            [str(interpreter), "-m", "server"],
            cwd=str(INSTALL_ROOT),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=log,
            creationflags=flags,
            close_fds=True,
        )

    if _wait_for_health(port):
        suffix = f", project {project_id}" if project_id else ""
        print(f"role server ready at {_base(port)} (pid {child.pid}{suffix})")
        return 0
    print(f"role server did not become healthy; see {log_path}", file=sys.stderr)
    return 1


def cmd_status(argv) -> int:
    port = _port()
    try:
        health = http_json("/api/health", port=port)
    except Exception:
        print(f"role server is not running (runtime {INSTALL_ROOT}, port {port})")
        return 1
    if health.get("status") != "ok":
        print(f"role server is not healthy (runtime {INSTALL_ROOT}, port {port})")
        return 1

    projects = http_json("/api/projects", port=port)
    mode = "machine" if (INSTALL_ROOT / "runtime.json").is_file() else "dev"
    print(f"mode {mode}")
    print(f"port {port}")
    print(f"projects {len(projects)}")
    return 0


def cmd_stop(argv) -> int:
    port = _port()
    pid_path = INSTALL_ROOT / ".osp" / "role-server.pid"

    try:
        http_json("/api/shutdown", method="POST", port=port)
    except Exception:
        if pid_path.is_file():
            _kill_recorded_pid(pid_path)

    stopped = _wait_for_down(port)
    if not stopped and pid_path.is_file():
        _kill_recorded_pid(pid_path)
        stopped = _wait_for_down(port)

    if pid_path.is_file():
        pid_path.unlink()
    print("role server stopped" if stopped else "role server did not stop")
    return 0 if stopped else 1


def _kill_recorded_pid(pid_path: Path) -> None:
    try:
        pid = int(pid_path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return
    try:
        os.kill(pid, 15)
    except OSError:
        pass


def cmd_projects(argv) -> int:
    port = _port()
    try:
        projects = http_json("/api/projects", port=port)
    except Exception:
        print(f"role server is not running (runtime {INSTALL_ROOT}, port {port})")
        return 1

    for entry in projects:
        suffix = " (missing)" if entry.get("missing") else ""
        print(f"{entry.get('id')}\t{entry.get('root')}{suffix}")
    return 0


def cmd_uninstall(argv) -> int:
    parser = argparse.ArgumentParser(prog="osp uninstall")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)

    if not args.yes:
        if not sys.stdin.isatty():
            print("uninstall requires --yes in noninteractive mode", file=sys.stderr)
            return 1
        try:
            answer = input(f"Remove OSP from {INSTALL_ROOT}? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("cancelled")
            return 1

    if cmd_stop([]) != 0:
        print("role server did not stop; uninstall cancelled", file=sys.stderr)
        return 1

    try:
        report = osp_setup.uninstall(str(INSTALL_ROOT), defer_tree=True)
    except osp_setup.SetupError as error:
        print(str(error), file=sys.stderr)
        return 1
    except OSError as error:
        print(f"cleanup failed: {error}", file=sys.stderr)
        return 1

    cleanup = report.get("cleanup")
    if cleanup:
        flags = getattr(subprocess, "DETACHED_PROCESS", 0)
        try:
            subprocess.Popen(
                ["cmd", "/c", cleanup],
                creationflags=flags,
                close_fds=True,
            )
        except OSError as error:
            print(f"cleanup failed: {error}", file=sys.stderr)
            return 1

    print(f"removed PATH entry: {report['path_removed']}")
    print(f"cleanup scheduled for {report['install']}")
    return 0


def cmd_delegate(verb, argv) -> int:
    env = os.environ.copy()
    env["OSP_RUNTIME_DIR"] = str(INSTALL_ROOT)
    completed = subprocess.run(
        [str(_node()), str(_roleloader()), DELEGATED[verb], *argv],
        env=env,
    )
    return completed.returncode


def cmd_script(verb, argv) -> int:
    completed = subprocess.run(
        [sys.executable, str(INSTALL_ROOT / "scripts" / SCRIPT_VERBS[verb]), *argv]
    )
    return completed.returncode


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("help", "--help", "-h"):
        usage()
        return 0

    verb, rest = args[0], args[1:]
    handlers = {
        "install": cmd_install,
        "version": cmd_version,
        "hook": cmd_hook,
        "serve": cmd_serve,
        "status": cmd_status,
        "stop": cmd_stop,
        "projects": cmd_projects,
        "uninstall": cmd_uninstall,
    }
    if verb in handlers:
        return handlers[verb](rest)
    if verb in DELEGATED:
        return cmd_delegate(verb, rest)
    if verb in SCRIPT_VERBS:
        return cmd_script(verb, rest)

    usage()
    print(f"unknown command: {verb}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
