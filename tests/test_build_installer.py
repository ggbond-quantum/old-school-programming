"""Build orchestrator (M6 C1/C3): payload staging without network or PyInstaller."""

import zipfile
from pathlib import Path

import pytest

from scripts import build_installer

ASSETS = ("server", "console/dist", "roles", "templates", "scripts", "cli")


def make_repo(root):
    """A fake repository with the assets the payload stages."""
    repo = Path(root)
    for name in ASSETS:
        folder = repo / name
        folder.mkdir(parents=True)
        (folder / "marker.txt").write_text(name, encoding="utf-8")

    cache_dir = repo / "server" / "__pycache__"
    cache_dir.mkdir()
    (cache_dir / "stale.pyc").write_text("", encoding="utf-8")
    (repo / "server" / "stale.pyc").write_text("", encoding="utf-8")

    trae = repo / ".trae"
    for name in ("commands", "rules", "skills", "templates"):
        folder = trae / name
        folder.mkdir(parents=True)
        (folder / "marker.txt").write_text(name, encoding="utf-8")
    (trae / "hooks.json").write_text("{}", encoding="utf-8")
    (trae / "views").mkdir()
    (trae / "views" / "extra.js").write_text("", encoding="utf-8")
    return repo


def make_sources(root):
    """Fake bundled tools: a managed Python, uv.exe, node.exe, and vendor dir."""
    root = Path(root)
    python_dir = root / "managed-python"
    python_dir.mkdir(parents=True)
    (python_dir / "python.exe").write_bytes(b"x" * 8192)
    (python_dir / "LICENSE.txt").write_text("Python license text", encoding="utf-8")

    uv_exe = root / "uv.exe"
    uv_exe.write_bytes(b"u" * 4096)
    node_exe = root / "node.exe"
    node_exe.write_bytes(b"n" * 4096)

    vendor = root / "vendor-cache" / "fastapi"
    vendor.mkdir(parents=True)
    (vendor / "__init__.py").write_text("", encoding="utf-8")

    return {
        "python": python_dir / "python.exe",
        "uv": uv_exe,
        "node": node_exe,
        "vendor": vendor.parent,
    }


def test_copy_assets_copies_the_listed_assets_and_filters_trae(tmp_path):
    repo = make_repo(tmp_path / "repo")
    payload = tmp_path / "build" / "payload"

    copied = build_installer.copy_assets(repo, payload)

    for name in ASSETS:
        assert (payload / name / "marker.txt").is_file()
    assert (payload / ".trae" / "hooks.json").is_file()
    for name in ("commands", "rules", "skills", "templates"):
        assert (payload / ".trae" / name / "marker.txt").is_file()

    assert not (payload / ".trae" / "views").exists()
    assert not (payload / "server" / "__pycache__").exists()
    assert not (payload / "server" / "stale.pyc").exists()
    assert copied


def test_stage_payload_builds_the_nested_bundle(tmp_path):
    repo = make_repo(tmp_path / "repo")
    sources = make_sources(tmp_path / "sources")
    build = tmp_path / "build"

    report = build_installer.stage_payload(
        repo, build, build / "cache", sources=sources
    )

    bundle = build / "payload" / "payload"
    assert (bundle / "python" / "python.exe").is_file()
    assert (bundle / "uv.exe").is_file()
    assert (bundle / "node.exe").is_file()
    assert (bundle / "vendor" / "fastapi" / "__init__.py").is_file()
    assert (bundle / "licenses" / "python.txt").read_text(encoding="utf-8") == (
        "Python license text"
    )
    assert (bundle / "licenses" / "node.txt").is_file()
    assert (bundle / "licenses" / "uv.txt").is_file()

    assert Path(report["payload"]) == build / "payload"
    assert "server" in report["assets"]
    assert ".trae" in report["assets"]
    assert {"python", "uv.exe", "node.exe", "vendor", "licenses"} <= set(
        report["bundle"]
    )
    assert report["size_mb"] > 0
    assert not (build / "osp-setup.exe").exists()


def test_main_no_exe_stages_without_running_pyinstaller(tmp_path, monkeypatch):
    repo = make_repo(tmp_path / "repo")
    calls = {}

    def fake_stage(repo_arg, build_arg, cache_arg, skip_download=False):
        calls["stage"] = (
            Path(repo_arg).resolve(),
            Path(build_arg).resolve(),
            Path(cache_arg).resolve(),
            skip_download,
        )
        return {
            "payload": str(Path(build_arg) / "payload"),
            "assets": [],
            "bundle": [],
            "size_mb": 0.0,
        }

    def fake_build(*args, **kwargs):
        raise AssertionError("build_exe must not run with --no-exe")

    monkeypatch.setattr(build_installer, "stage_payload", fake_stage)
    monkeypatch.setattr(build_installer, "build_exe", fake_build)

    code = build_installer.main(["--no-exe", "--json"], repo=repo)

    assert code == 0
    assert calls["stage"] == (
        repo.resolve(),
        (repo / "build").resolve(),
        (repo / "build" / "cache").resolve(),
        False,
    )
    assert (repo / "build").is_dir()


def test_cached_python_archive_reuses_the_cached_download(tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()
    archive = cache / "python-3.12.13-embed-amd64.zip"
    archive.write_bytes(b"zip")

    assert build_installer.cached_python_archive(cache) == archive


def test_cached_python_archive_reports_a_missing_download(tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()

    with pytest.raises(build_installer.BuildError) as info:
        build_installer.cached_python_archive(cache)

    message = str(info.value)
    assert "--skip-download" in message
    assert "python-3.12" in message
    assert str(cache) in message


def test_stage_vendor_reports_a_missing_skip_download_cache(tmp_path):
    payload = tmp_path / "payload"
    cache = tmp_path / "cache"
    cache.mkdir()

    with pytest.raises(build_installer.BuildError) as info:
        build_installer.stage_vendor(payload, cache, skip_download=True)

    assert "--skip-download" in str(info.value)


def test_stage_vendor_copies_the_cached_packages(tmp_path):
    payload = tmp_path / "payload"
    cache = tmp_path / "cache"
    fastapi = cache / "vendor" / "fastapi"
    fastapi.mkdir(parents=True)
    (fastapi / "__init__.py").write_text("", encoding="utf-8")

    build_installer.stage_vendor(payload, cache, skip_download=True)

    assert (payload / "vendor" / "fastapi" / "__init__.py").is_file()


def test_stage_vendor_installs_for_the_bundled_python(tmp_path, monkeypatch):
    payload = tmp_path / "payload"
    cache = tmp_path / "cache"
    python_exe = tmp_path / "python" / "python.exe"
    calls = []

    monkeypatch.setattr(build_installer.shutil, "which", lambda name: "uv")

    def fake_run(command, check=False):
        calls.append(command)
        return None

    monkeypatch.setattr(build_installer.subprocess, "run", fake_run)

    build_installer.stage_vendor(payload, cache, python_exe=python_exe)

    command = calls[0]
    assert "--target" in command
    assert "--python" in command
    assert str(python_exe) in command
    assert "fastapi" in command
    assert "uvicorn" in command


def test_stage_licenses_copies_found_texts_and_writes_source_notes(tmp_path):
    payload = tmp_path / "payload"
    python_dir = tmp_path / "python"
    python_dir.mkdir()
    (python_dir / "LICENSE.txt").write_text("PSF", encoding="utf-8")
    uv_exe = tmp_path / "uv.exe"
    uv_exe.write_text("uv", encoding="utf-8")
    node_exe = tmp_path / "node.exe"
    node_exe.write_text("node", encoding="utf-8")

    written = build_installer.stage_licenses(
        payload,
        python_source=python_dir / "python.exe",
        uv_source=uv_exe,
        node_source=node_exe,
    )

    licenses = payload / "licenses"
    assert (licenses / "python.txt").read_text(encoding="utf-8") == "PSF"
    assert "https://" in (licenses / "node.txt").read_text(encoding="utf-8")
    assert "https://" in (licenses / "uv.txt").read_text(encoding="utf-8")
    assert len(written) == 3


def test_stage_python_extracts_an_embeddable_zip(tmp_path):
    archive = tmp_path / "python-3.12.13-embed-amd64.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("python.exe", "")

    build_installer.stage_python(archive, tmp_path / "payload")

    assert (tmp_path / "payload" / "python" / "python.exe").is_file()
