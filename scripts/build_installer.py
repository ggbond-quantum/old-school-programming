#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build the per-user Windows installer (M6 C1/C3).

Standard-library orchestrator. It stages ``build/payload/`` (repo assets plus a
nested offline bundle: Python 3.12, ``uv.exe``, ``node.exe``, vendored
fastapi/uvicorn, and licenses) and then runs PyInstaller one-file to produce
``build/osp-setup.exe``. Build-time network is allowed once; downloaded files
live in ``build/cache/`` and ``--skip-download`` reuses them. Nothing under
``build/`` is committed.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ASSET_DIRS = ("server", "console/dist", "roles", "templates", "scripts", "cli")
TRAE_ENTRIES = ("commands", "rules", "skills", "templates", "hooks.json")
BUNDLE_DIRNAME = "payload"
PYTHON_VERSION = "3.12"
PYTHON_EMBED_NAME = "python-3.12.13-embed-amd64.zip"
PYTHON_EMBED_URL = (
    "https://www.python.org/ftp/python/3.12.13/" + PYTHON_EMBED_NAME
)
PYTHON_LICENSE_URL = "https://docs.python.org/3/license.html"
NODE_LICENSE_URL = "https://github.com/nodejs/node/blob/main/LICENSE"
UV_LICENSE_URL = "https://github.com/astral-sh/uv/blob/main/LICENSE-APACHE"
LICENSE_NAMES = ("LICENSE", "LICENSE.txt", "LICENSE-APACHE", "LICENSE-MIT", "COPYING")
SKIP_PARTS = {"__pycache__"}
SKIP_SUFFIXES = (".pyc", ".tmp")


class BuildError(Exception):
    """A refusal the build must stop and report."""


def _skip(path: Path) -> bool:
    if path.name.endswith(SKIP_SUFFIXES):
        return True
    return any(part in SKIP_PARTS for part in path.parts)


def copy_tree(source, target) -> list:
    """Copy the files under ``source`` into ``target``, skipping caches."""
    source = Path(source)
    target = Path(target)
    written = []
    for path in sorted(source.rglob("*")):
        if _skip(path):
            continue
        if path.is_dir():
            (target / path.relative_to(source)).mkdir(parents=True, exist_ok=True)
            continue
        destination = target / path.relative_to(source)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        written.append(destination)
    return written


def copy_assets(repo, payload_dir) -> list:
    """Copy the repo assets the installer ships (and only those from .trae/)."""
    repo = Path(repo)
    payload_dir = Path(payload_dir)
    written = []
    for name in ASSET_DIRS:
        source = repo / name
        if not source.is_dir():
            raise BuildError(f"missing repo asset: {source}")
        written.extend(copy_tree(source, payload_dir / name))

    trae = repo / ".trae"
    for name in TRAE_ENTRIES:
        source = trae / name
        if not source.exists():
            raise BuildError(f"missing repo asset: {source}")
        if source.is_dir():
            written.extend(copy_tree(source, payload_dir / ".trae" / name))
        else:
            destination = payload_dir / ".trae" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            written.append(destination)
    return written


def _uv_python_exe():
    """The local uv-managed Python 3.12 interpreter, if one is installed."""
    uv = shutil.which("uv")
    if not uv:
        return None
    try:
        result = subprocess.run(
            [uv, "python", "find", PYTHON_VERSION],
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    path = Path(result.stdout.strip())
    return path if path.is_file() else None


def cached_python_archive(cache_dir) -> Path:
    """The cached Python embeddable zip; ``--skip-download`` must fail loudly."""
    cache = Path(cache_dir)
    matches = sorted(cache.glob("python-3.12*-embed-amd64.zip"))
    if matches:
        return matches[0]
    raise BuildError(
        "--skip-download: no cached Python archive in "
        f"{cache} (expected python-3.12*-embed-amd64.zip); "
        "run once without --skip-download to download it"
    )


def download_python_archive(cache_dir) -> Path:
    """Download the official embeddable zip once and cache it."""
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / PYTHON_EMBED_NAME
    if target.is_file():
        return target
    partial = cache / (PYTHON_EMBED_NAME + ".part")
    try:
        urllib.request.urlretrieve(PYTHON_EMBED_URL, partial)
    except OSError as error:
        if partial.exists():
            partial.unlink()
        raise BuildError(f"cannot download {PYTHON_EMBED_URL}: {error}") from error
    os.replace(partial, target)
    return target


def find_python(cache_dir, skip_download=False):
    """Prefer an installed uv-managed 3.12, then the cached embeddable zip."""
    found = _uv_python_exe()
    if found:
        return found
    if skip_download:
        return cached_python_archive(cache_dir)

    uv = shutil.which("uv")
    if uv:
        subprocess.run([uv, "python", "install", PYTHON_VERSION], check=True)
        found = _uv_python_exe()
        if found:
            return found
    return download_python_archive(cache_dir)


def stage_python(source, payload_dir) -> Path:
    """Copy a managed interpreter directory or unpack the embeddable zip."""
    source = Path(source)
    target = Path(payload_dir) / "python"
    if target.exists():
        shutil.rmtree(target)

    if source.is_dir():
        shutil.copytree(source, target)
    elif source.suffix.lower() == ".zip":
        with zipfile.ZipFile(source) as archive:
            archive.extractall(target)
    elif source.is_file():
        shutil.copytree(source.parent, target)
    else:
        raise BuildError(f"bundled Python source is missing: {source}")

    exe = target / "python.exe"
    if not exe.is_file():
        raise BuildError(f"bundled Python has no python.exe: {source}")
    return exe


def stage_tool(name, source, payload_dir) -> Path:
    """Copy ``uv.exe`` or ``node.exe`` into the nested bundle."""
    source = Path(source) if source else None
    if not source or not source.is_file():
        raise BuildError(f"{name} was not found on PATH")
    target = Path(payload_dir) / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return target


def stage_vendor(payload_dir, cache_dir, skip_download=False, python_exe=None) -> Path:
    """Install fastapi/uvicorn into the cache, then copy them into the bundle."""
    cache = Path(cache_dir)
    vendor_cache = cache / "vendor"
    target = Path(payload_dir) / "vendor"

    if skip_download:
        if not vendor_cache.is_dir():
            raise BuildError(
                "--skip-download: no cached vendor packages in "
                f"{cache}; run once without --skip-download to install them"
            )
        copy_tree(vendor_cache, target)
        return target

    uv = shutil.which("uv")
    if not uv:
        raise BuildError("uv was not found on PATH")
    if vendor_cache.exists():
        shutil.rmtree(vendor_cache)
    vendor_cache.mkdir(parents=True, exist_ok=True)
    command = [uv, "pip", "install", "--target", str(vendor_cache)]
    if python_exe:
        command.extend(["--python", str(python_exe)])
    command.extend(["fastapi", "uvicorn"])
    subprocess.run(command, check=True)
    copy_tree(vendor_cache, target)
    return target


def _find_license(source):
    if not source:
        return None
    source = Path(source)
    directory = source if source.is_dir() else source.parent
    for name in LICENSE_NAMES:
        candidate = directory / name
        if candidate.is_file():
            return candidate
    return None


def stage_licenses(
    payload_dir, python_source=None, uv_source=None, node_source=None
) -> list:
    """Ship Python/Node/uv license texts; write a source note when not local."""
    licenses = Path(payload_dir) / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    entries = (
        ("python.txt", "Python", PYTHON_LICENSE_URL, python_source),
        ("node.txt", "Node.js", NODE_LICENSE_URL, node_source),
        ("uv.txt", "uv", UV_LICENSE_URL, uv_source),
    )
    written = []
    for filename, label, url, source in entries:
        target = licenses / filename
        found = _find_license(source)
        if found:
            shutil.copy2(found, target)
        else:
            target.write_text(
                f"{label} license text was not found on this build machine.\n"
                f"Upstream license: {url}\n",
                encoding="utf-8",
            )
        written.append(target)
    return written


def _size_mb(root) -> float:
    total = sum(
        path.stat().st_size for path in Path(root).rglob("*") if path.is_file()
    )
    return round(total / (1024 * 1024), 2)


def stage_payload(repo, build_dir, cache_dir, skip_download=False, sources=None):
    """Stage ``build/payload/`` and its nested offline ``payload/`` bundle."""
    build = Path(build_dir)
    cache = Path(cache_dir)
    payload = build / "payload"
    if payload.exists():
        shutil.rmtree(payload)
    payload.mkdir(parents=True)
    copy_assets(repo, payload)

    bundle = payload / BUNDLE_DIRNAME
    bundle.mkdir(parents=True)
    sources = dict(sources or {})

    python_source = sources.get("python") or find_python(cache, skip_download)
    uv_source = sources.get("uv") or shutil.which("uv")
    node_source = sources.get("node") or shutil.which("node")

    stage_python(python_source, bundle)
    stage_tool("uv.exe", uv_source, bundle)
    stage_tool("node.exe", node_source, bundle)

    if "vendor" in sources:
        if sources["vendor"] is not None:
            copy_tree(sources["vendor"], bundle / "vendor")
    else:
        stage_vendor(
            bundle,
            cache,
            skip_download,
            python_exe=bundle / "python" / "python.exe",
        )

    stage_licenses(bundle, python_source, uv_source, node_source)

    return {
        "payload": str(payload),
        "assets": sorted(set(ASSET_DIRS) | {".trae"}),
        "bundle": sorted(path.name for path in bundle.iterdir()),
        "size_mb": _size_mb(payload),
    }


def write_runtime_hook(build_dir) -> Path:
    """Write the hook the one-file exe runs before ``osp_setup_gui``.

    ``--windowed`` leaves ``sys.stdout`` unset, so the hook points it at the
    null device and the silent mode's ``print`` does not crash. It also makes
    ``osp_setup.create_venv`` use the payload copied into the install directory:
    the one-file extraction directory (``sys._MEIPASS``) is deleted when the
    installer exits, so a venv built from it would lose its base interpreter.
    """
    hooks = Path(build_dir) / "hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    hook = hooks / "runtime_hook.py"
    hook.write_text(
        "import os\n"
        "import sys\n"
        "from pathlib import Path\n"
        "\n"
        "if sys.stdout is None:\n"
        '    sys.stdout = open(os.devnull, "w", encoding="utf-8")\n'
        "if sys.stderr is None:\n"
        '    sys.stderr = open(os.devnull, "w", encoding="utf-8")\n'
        "\n"
        "from scripts import osp_setup\n"
        "\n"
        "_original_create_venv = osp_setup.create_venv\n"
        "\n"
        "\n"
        "def _create_venv_for_this_install(install, uv_exe, base_python):\n"
        "    # copy_payload already copied <payload>/payload into <install>/payload.\n"
        "    install = Path(install)\n"
        "    payload = install / \"payload\"\n"
        "    return _original_create_venv(\n"
        "        install, payload / \"uv.exe\", payload / \"python\" / \"python.exe\"\n"
        "    )\n"
        "\n"
        "\n"
        "osp_setup.create_venv = _create_venv_for_this_install\n",
        encoding="utf-8",
    )
    return hook


def clean_build(build_dir) -> None:
    """Remove regenerable outputs; the download cache survives."""
    build = Path(build_dir)
    for name in ("payload", "pyinstaller", ".pyinstaller-venv", "hooks"):
        target = build / name
        if target.exists():
            shutil.rmtree(target)
    for name in ("osp-setup.exe", "osp-setup.spec"):
        target = build / name
        if target.is_file():
            target.unlink()


def build_exe(repo, build_dir):
    """Create a PyInstaller venv and produce ``build/osp-setup.exe``."""
    repo = Path(repo).resolve()
    build = Path(build_dir).resolve()
    bundle = build / "payload" / BUNDLE_DIRNAME
    base_python = bundle / "python" / "python.exe"
    if not base_python.is_file():
        raise BuildError(f"staged Python is missing: {base_python}")

    uv = shutil.which("uv")
    if not uv:
        raise BuildError("uv was not found on PATH")

    venv = build / ".pyinstaller-venv"
    subprocess.run(
        [
            uv,
            "venv",
            "--allow-existing",
            "--python",
            str(base_python),
            str(venv),
        ],
        check=True,
    )
    venv_python = venv / "Scripts" / "python.exe"
    subprocess.run(
        [uv, "pip", "install", "--python", str(venv_python), "pyinstaller"],
        check=True,
    )
    hook = write_runtime_hook(build)

    subprocess.run(
        [
            str(venv_python),
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onefile",
            "--windowed",
            "--name",
            "osp-setup",
            "--add-data",
            f"{build / 'payload'};payload",
            "--paths",
            str(repo),
            "--runtime-hook",
            str(hook),
            "--distpath",
            str(build),
            "--workpath",
            str(build / "pyinstaller"),
            "--specpath",
            str(build),
            str(repo / "scripts" / "osp_setup_gui.py"),
        ],
        check=True,
        cwd=str(repo),
    )

    exe = build / "osp-setup.exe"
    if not exe.is_file():
        raise BuildError(f"PyInstaller did not produce {exe}")
    return {
        "exe": str(exe),
        "exe_size_mb": round(exe.stat().st_size / (1024 * 1024), 2),
    }


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Build build/osp-setup.exe and its staged offline payload."
    )
    parser.add_argument(
        "--skip-download", action="store_true", help="reuse build/cache/"
    )
    parser.add_argument(
        "--no-exe", action="store_true", help="stage build/payload/ only"
    )
    parser.add_argument(
        "--clean", action="store_true", help="remove regenerable build outputs"
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    return parser.parse_args(argv)


def main(argv=None, repo=None):
    args = parse_args(argv)
    repo = Path(repo).resolve() if repo else Path(__file__).resolve().parents[1]
    build = repo / "build"
    cache = build / "cache"

    if args.clean:
        clean_build(build)
    build.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)

    try:
        report = stage_payload(
            repo, build, cache, skip_download=args.skip_download
        )
        if not args.no_exe:
            report.update(build_exe(repo, build))
    except (BuildError, OSError, subprocess.SubprocessError) as error:
        if args.json:
            print(json.dumps({"error": str(error)}, ensure_ascii=False))
        print(f"build failed: {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print(f"payload {report['payload']} ({report['size_mb']} MB)")
    for name in report["assets"]:
        print(f"asset {name}")
    for name in report["bundle"]:
        print(f"bundle {name}")
    if report.get("exe"):
        print(f"exe {report['exe']} ({report['exe_size_mb']} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
