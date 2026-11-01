#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Installer core for the OSP machine runtime (M6).

The GUI and the silent self-test both call this module; it owns the payload
copy, the uv-created environment, the vendored packages, the ``bin`` shims, the
per-user PATH entry, and the HKCU uninstall key. Standard library only: paths
are passed as argument arrays, never as shell strings, and nothing here touches
the network.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime
from pathlib import Path

APP_NAME = "OSP"
PATH_KEY = r"Environment"
PATH_VALUE_NAME = "Path"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\OSP"
PAYLOAD_DIRNAME = "payload"
BIN_DIRNAME = "bin"
PAYLOAD_ASSETS = (
    "server",
    "console/dist",
    "skills",
    "roles",
    "rules",
    "templates",
    "scripts",
    "cli",
    PAYLOAD_DIRNAME,
)
SKIP_REGISTRY_ENV = "OSP_SETUP_SKIP_REGISTRY"

# The in-memory registry backend used by tests and by non-Windows hosts.
_MEMORY = {"path": "", "uninstall": None}


class SetupError(Exception):
    """A refusal the installer must show and exit 1 on."""


def default_install_dir() -> Path:
    """``%LOCALAPPDATA%\\Programs\\OSP`` on Windows, a per-user path elsewhere."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
        return Path(base) / "Programs" / "OSP"
    return Path.home() / ".local" / "share" / "OSP"


def venv_python(install) -> Path:
    """The interpreter inside ``<install>/.venv``."""
    install = Path(install)
    if os.name == "nt":
        return install / ".venv" / "Scripts" / "python.exe"
    return install / ".venv" / "bin" / "python"


def merge_path(existing: str, entry: str) -> str:
    """Append ``entry`` once, after the existing entries, ignoring case.

    Existing segments are kept verbatim (trailing separators, spaces, and
    duplicates included); they are only compared case-insensitively with
    trailing separators ignored to decide whether ``entry`` is present.
    """
    entry = entry.strip().strip(";").rstrip("\\/")
    parts = [part for part in str(existing or "").split(";") if part != ""]
    key = entry.rstrip("\\/").casefold()
    present = any(part.rstrip("\\/").casefold() == key for part in parts)
    if entry and not present:
        parts.append(entry)
    return ";".join(parts)


def remove_path(existing: str, entry: str) -> str:
    """Remove ``entry``, keeping every other segment exactly as it was."""
    key = entry.strip().rstrip("\\/").casefold()
    parts = [part for part in str(existing or "").split(";") if part != ""]
    kept = [part for part in parts if part.rstrip("\\/").casefold() != key]
    return ";".join(kept)


def _use_registry() -> bool:
    return os.name == "nt" and os.environ.get(SKIP_REGISTRY_ENV) != "1"


def read_user_path() -> str:
    """Read ``HKCU\\Environment\\Path``; the memory backend off Windows/tests."""
    if not _use_registry():
        return _MEMORY["path"]
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, PATH_KEY) as key:
            value, _kind = winreg.QueryValueEx(key, PATH_VALUE_NAME)
            return value
    except FileNotFoundError:
        return ""


def write_user_path(value: str) -> None:
    """Write ``HKCU\\Environment\\Path``; the memory backend off Windows/tests."""
    if not _use_registry():
        _MEMORY["path"] = value
        return
    import winreg

    with winreg.CreateKeyEx(
        winreg.HKEY_CURRENT_USER, PATH_KEY, 0, winreg.KEY_SET_VALUE
    ) as key:
        winreg.SetValueEx(key, PATH_VALUE_NAME, 0, winreg.REG_EXPAND_SZ, value)


def read_uninstall_key():
    """Return the HKCU uninstall entry as a dict, or ``None``."""
    if not _use_registry():
        return dict(_MEMORY["uninstall"]) if _MEMORY["uninstall"] else None
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as key:
            found = {}
            for name in (
                "DisplayName",
                "DisplayVersion",
                "InstallLocation",
                "UninstallString",
                "Publisher",
            ):
                try:
                    found[name], _kind = winreg.QueryValueEx(key, name)
                except FileNotFoundError:
                    pass
            return found
    except FileNotFoundError:
        return None


def write_uninstall_key(install, version) -> dict:
    """Write the per-user uninstall entry; returns the stored values."""
    install = Path(install)
    data = {
        "DisplayName": APP_NAME,
        "DisplayVersion": str(version),
        "InstallLocation": str(install),
        "UninstallString": f'"{install / BIN_DIRNAME / "osp-uninstall.cmd"}"',
        "Publisher": APP_NAME,
    }
    if not _use_registry():
        _MEMORY["uninstall"] = dict(data)
        return data
    import winreg

    with winreg.CreateKeyEx(
        winreg.HKEY_CURRENT_USER, UNINSTALL_KEY, 0, winreg.KEY_SET_VALUE
    ) as key:
        for name, value in data.items():
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)
    return data


def delete_uninstall_key() -> None:
    """Remove the HKCU uninstall entry; a missing key is not an error."""
    if not _use_registry():
        _MEMORY["uninstall"] = None
        return
    import winreg

    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY)
    except FileNotFoundError:
        pass


def _write_cmd(path: Path, lines) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8", newline="")
    return path


def write_shims(bin_dir, install):
    """Write ``osp.cmd``, ``python.cmd``, and ``osp-uninstall.cmd``."""
    bin_dir = Path(bin_dir)
    install = Path(install)
    interpreter = venv_python(install)
    osp_cli = install / "cli" / "osp.py"
    bundled_python = install / PAYLOAD_DIRNAME / "python" / "python.exe"

    written = []
    written.append(
        _write_cmd(
            bin_dir / "osp.cmd",
            [
                "@echo off",
                f'"{interpreter}" "{osp_cli}" %*',
            ],
        )
    )
    written.append(
        _write_cmd(
            bin_dir / "python.cmd",
            [
                "@echo off",
                f'"{bundled_python}" %*',
            ],
        )
    )
    written.append(
        _write_cmd(
            bin_dir / "osp-uninstall.cmd",
            [
                "@echo off",
                f'"{interpreter}" "{osp_cli}" uninstall --yes %*',
            ],
        )
    )
    return written


def _skip(path: Path) -> bool:
    if path.name.endswith(".pyc") or path.name.endswith(".tmp"):
        return True
    return any(part == "__pycache__" for part in path.parts)


def _copy_file(source: Path, target: Path, install: Path, force: bool, written) -> None:
    if target.exists() and not force:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    written.append(_relative(target, install))


def _copy_tree(source: Path, target: Path, install: Path, force: bool, written) -> None:
    for path in sorted(source.rglob("*")):
        if _skip(path):
            continue
        relative = path.relative_to(source)
        if path.is_dir():
            (target / relative).mkdir(parents=True, exist_ok=True)
            continue
        _copy_file(path, target / relative, install, force, written)


def _relative(path: Path, base: Path) -> str:
    try:
        return Path(path).relative_to(base).as_posix()
    except ValueError:
        return str(path)


def copy_payload(payload_dir, install, force=False):
    """Copy the staged payload assets into the install root."""
    payload_dir = Path(payload_dir)
    install = Path(install)
    if not payload_dir.is_dir():
        raise SetupError(f"payload directory is missing: {payload_dir}")

    written = []
    for name in PAYLOAD_ASSETS:
        source = payload_dir / name
        if not source.exists():
            raise SetupError(f"missing payload asset: {source}")
        target = install / name
        if source.is_dir():
            _copy_tree(source, target, install, force, written)
        else:
            _copy_file(source, target, install, force, written)
    return written


def create_venv(install, uv_exe, base_python) -> Path:
    """Create a fresh ``<install>/.venv`` with the bundled uv."""
    install = Path(install)
    interpreter = venv_python(install)
    uv_exe = Path(uv_exe)
    base_python = Path(base_python)
    if not uv_exe.is_file():
        raise SetupError(f"bundled uv is missing: {uv_exe}")
    if not base_python.is_file():
        raise SetupError(f"bundled python is missing: {base_python}")

    install.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(uv_exe),
            "venv",
            "--clear",
            "--python",
            str(base_python),
            str(install / ".venv"),
        ],
        check=True,
    )
    if not interpreter.exists():
        raise SetupError(f"uv did not create the environment: {interpreter}")
    return interpreter


def site_packages_dir(install) -> Path:
    """Where vendored packages go inside the install ``.venv``."""
    venv = Path(install) / ".venv"
    if os.name == "nt":
        return venv / "Lib" / "site-packages"
    matches = sorted(venv.glob("lib/python*/site-packages"))
    if matches:
        return matches[0]
    return venv / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"


def vendor_packages(install, vendor_dir=None):
    """Copy ``payload/vendor/*`` into the environment's site-packages."""
    install = Path(install)
    vendor = Path(vendor_dir) if vendor_dir else install / PAYLOAD_DIRNAME / "vendor"
    if not vendor.is_dir():
        raise SetupError(f"vendored packages are missing: {vendor}")

    target = site_packages_dir(install)
    written = []
    _copy_tree(vendor, target, install, False, written)
    return written


def write_runtime_files(install, version, port, python_install=None):
    """Write ``runtime.json`` and, only when absent, ``projects.json``."""
    install = Path(install)
    runtime = install / "runtime.json"
    registry = install / "projects.json"
    python = str(venv_python(python_install or install))

    _write_json(runtime, {"version": str(version), "port": int(port), "python": python})
    written = [runtime]
    if not registry.exists():
        _write_json(registry, {"version": 1, "projects": []})
        written.append(registry)
    return written


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    os.replace(temp, path)


def _copy_fallbacks(install):
    """Put ``node.exe`` and ``uv.exe`` on ``bin`` from the bundled payload."""
    install = Path(install)
    bin_dir = install / BIN_DIRNAME
    payload = install / PAYLOAD_DIRNAME
    written = []
    for name in ("node.exe", "uv.exe"):
        source = payload / name
        if not source.is_file():
            continue
        target = bin_dir / name
        bin_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        written.append(_relative(target, install))
    return written


def install(
    install_dir,
    payload_dir,
    version,
    port=None,
    add_path=True,
    skip_venv=False,
    uv_exe=None,
    base_python=None,
):
    """Copy the payload, build the environment, and register the install."""
    install_root = Path(install_dir).expanduser().resolve()
    payload = Path(payload_dir).expanduser().resolve()
    install_root.parent.mkdir(parents=True, exist_ok=True)
    workspace = Path(
        tempfile.mkdtemp(prefix=".osp-install-", dir=install_root.parent)
    )
    previous = workspace / "previous"
    had_install = install_root.exists()
    backup_complete = False
    mutated = False
    recovered = False
    completed = False

    try:
        if had_install:
            shutil.copytree(install_root, previous)
            backup_complete = True

        if port is None:
            try:
                runtime = json.loads(
                    (install_root / "runtime.json").read_text(encoding="utf-8-sig")
                )
            except (OSError, json.JSONDecodeError):
                runtime = {}
            port = runtime.get("port") or 6677

        mutated = True
        if had_install:
            for name in PAYLOAD_ASSETS:
                managed = install_root / name
                if managed.is_dir():
                    shutil.rmtree(managed)
                elif managed.exists():
                    managed.unlink()

        files = copy_payload(payload, install_root, force=True)
        bin_dir = install_root / BIN_DIRNAME
        bin_dir.mkdir(parents=True, exist_ok=True)

        if skip_venv:
            interpreter = venv_python(install_root)
        else:
            bundle = payload / PAYLOAD_DIRNAME
            uv = Path(uv_exe) if uv_exe else bundle / "uv.exe"
            base = Path(base_python) if base_python else bundle / "python" / "python.exe"
            create_venv(install_root, uv, base)
            interpreter = venv_python(install_root)

        files.extend(vendor_packages(install_root, payload / PAYLOAD_DIRNAME / "vendor"))
        files.extend(
            _relative(path, install_root)
            for path in write_shims(bin_dir, install_root)
        )
        files.extend(_copy_fallbacks(install_root))
        files.extend(
            _relative(path, install_root)
            for path in write_runtime_files(install_root, version, port)
        )

        path_added = False
        if add_path:
            entry = str(install_root / BIN_DIRNAME)
            before = read_user_path()
            after = merge_path(before, entry)
            if after != before:
                write_user_path(after)
                path_added = True

        write_uninstall_key(install_root, version)
        completed = True

        return {
            "install": str(install_root),
            "port": int(port),
            "path_added": path_added,
            "venv": str(interpreter),
            "files": sorted(set(files)),
        }
    except BaseException:
        if mutated:
            if backup_complete:
                if install_root.exists():
                    shutil.rmtree(install_root)
                shutil.copytree(previous, install_root)
                recovered = True
            elif not had_install:
                shutil.rmtree(install_root, ignore_errors=True)
                recovered = True
        raise
    finally:
        if completed or recovered or not mutated:
            shutil.rmtree(workspace, ignore_errors=True)


def _assert_deletable(install: Path) -> None:
    target = Path(install).resolve()
    here = Path(__file__).resolve()
    home = Path.home().resolve()
    if target == target.parent or target == home:
        raise SetupError(f"refusing to delete {target}")
    if target == here or target in here.parents:
        raise SetupError("refusing to delete the directory running the installer")


def _write_cleanup_script(install_root: Path) -> Path:
    """Write a retrying ``rmdir`` script to %TEMP%; the running venv can lock.

    The first attempt may only remove part of the tree, so the script retries
    for ~30 seconds and exits early once the directory is gone.
    """
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    path = Path(tempfile.gettempdir()) / f"osp-cleanup-{stamp}.cmd"
    return _write_cmd(
        path,
        [
            "@echo off",
            "for /l %%i in (1,1,30) do (",
            f'  if not exist "{install_root}" exit /b 0',
            "  ping 127.0.0.1 -n 2 >nul",
            f'  rmdir /s /q "{install_root}" >nul 2>&1',
            ")",
            "exit /b 1",
        ],
    )


def _role_server_request(port, path, method="GET"):
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=b"" if method == "POST" else None,
        method=method,
    )
    with urllib.request.urlopen(request, timeout=1) as response:
        return json.loads(response.read().decode("utf-8"))


def _stop_role_server(install_root: Path) -> None:
    try:
        runtime = json.loads(
            (install_root / "runtime.json").read_text(encoding="utf-8-sig")
        )
    except (OSError, json.JSONDecodeError):
        runtime = {}
    port = int(runtime.get("port") or 6677)

    try:
        _role_server_request(port, "/api/shutdown", method="POST")
    except Exception:
        pass

    deadline = time.monotonic() + 5.0
    while True:
        try:
            health = _role_server_request(port, "/api/health")
        except Exception:
            return
        if health.get("status") != "ok":
            return
        if time.monotonic() >= deadline:
            raise SetupError("role server did not stop; uninstall cancelled")
        time.sleep(0.1)


def uninstall(install_dir, remove_path_entry=True, defer_tree=False):
    """Stop the role server, then remove registration and the install tree.

    ``defer_tree`` is for a live ``osp uninstall`` that runs from inside the
    install: it returns the path of a retrying cleanup ``.cmd`` the CLI spawns
    detached so the directory can disappear after this process exits.
    """
    install_root = Path(install_dir).expanduser().resolve()
    _stop_role_server(install_root)
    path_removed = False
    if remove_path_entry:
        entry = str(install_root / BIN_DIRNAME)
        before = read_user_path()
        after = remove_path(before, entry)
        if after != before:
            write_user_path(after)
            path_removed = True

    delete_uninstall_key()

    if defer_tree:
        cleanup = _write_cleanup_script(install_root)
        return {
            "install": str(install_root),
            "removed": False,
            "path_removed": path_removed,
            "cleanup": str(cleanup),
        }

    removed = False
    if install_root.exists():
        _assert_deletable(install_root)
        try:
            shutil.rmtree(install_root)
        except OSError as error:
            raise SetupError(f"cleanup failed for {install_root}: {error}") from error
        removed = True
    return {
        "install": str(install_root),
        "removed": removed,
        "path_removed": path_removed,
        "cleanup": None,
    }


def wire_project(
    install_dir,
    target,
    python=None,
    agent="trae",
    agent_home=None,
    agent_plugin=True,
    hooks=True,
    force=False,
    upgrade=False,
    dry_run=False,
):
    """Wire a project through the M5 installer, using the installed runtime."""
    install_root = Path(install_dir).expanduser().resolve()
    interpreter = python
    if not interpreter:
        candidate = venv_python(install_root)
        interpreter = str(candidate) if candidate.exists() else sys.executable

    from scripts import osp_install

    report = osp_install.install(
        target=target,
        runtime_dir=install_root,
        python=interpreter,
        agent=agent,
        agent_home=agent_home,
        agent_plugin=agent_plugin,
        venv=False,
        hooks=hooks,
        force=force,
        upgrade=upgrade,
        dry_run=dry_run,
        repo=install_root,
    )
    report = dict(report)
    report["project_id"] = (report.get("project") or {}).get("id")
    return report
