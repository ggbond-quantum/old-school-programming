"""Installer core (M6 C2-C6): payload, shims, PATH, registry, uninstall."""

import json
import os
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from scripts import osp_install, osp_setup

ASSETS = (
    "server",
    "console/dist",
    "skills",
    "roles",
    "rules",
    "templates",
    "scripts",
    "cli",
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


def make_payload(root):
    """A fake staged payload: repo assets plus bundled python/uv/node/vendor."""
    root = Path(root)
    for name in ASSETS:
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "marker.txt").write_text(name, encoding="utf-8")

    bundled = root / "payload"
    (bundled / "python").mkdir(parents=True, exist_ok=True)
    (bundled / "python" / "python.exe").write_text("", encoding="utf-8")
    (bundled / "node.exe").write_text("node", encoding="utf-8")
    (bundled / "uv.exe").write_text("uv", encoding="utf-8")
    vendor = bundled / "vendor" / "fastapi"
    vendor.mkdir(parents=True, exist_ok=True)
    (vendor / "__init__.py").write_text("", encoding="utf-8")
    return root


def file_snapshot(root):
    root = Path(root)
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


@pytest.fixture
def memory_registry(monkeypatch):
    """Use the in-memory registry backend and start each test clean."""
    monkeypatch.setenv("OSP_SETUP_SKIP_REGISTRY", "1")
    osp_setup._MEMORY.update(path="", uninstall=None)
    return osp_setup._MEMORY


@pytest.fixture
def no_role_server(monkeypatch):
    def connection_refused(*args, **kwargs):
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(urllib.request, "urlopen", connection_refused)


def test_merge_path_appends_once_and_ignores_case():
    existing = r"C:\Windows\System32;C:\Tools\\"
    assert osp_setup.merge_path(existing, r"C:\OSP\bin") == (
        r"C:\Windows\System32;C:\Tools\\;C:\OSP\bin"
    )

    merged = osp_setup.merge_path(existing, r"C:\OSP\bin")
    assert osp_setup.merge_path(merged, r"c:\osp\BIN") == merged
    assert osp_setup.merge_path(merged, r"C:\OSP\bin") == merged


def test_merge_path_keeps_unrelated_segments_verbatim():
    existing = r"C:\A ;C:\A ;C:\A\\"
    merged = osp_setup.merge_path(existing, r"C:\OSP\bin")
    assert merged == r"C:\A ;C:\A ;C:\A\\;C:\OSP\bin"


def test_merge_path_handles_empty_and_single_entries():
    assert osp_setup.merge_path("", r"C:\OSP\bin") == r"C:\OSP\bin"
    assert osp_setup.merge_path(r"C:\OSP\bin", r"C:\OSP\bin") == r"C:\OSP\bin"


def test_remove_path_is_case_insensitive_and_exact():
    assert (
        osp_setup.remove_path(r"C:\A;C:\OSP\bin;C:\B", r"c:\osp\BIN")
        == r"C:\A;C:\B"
    )
    assert osp_setup.remove_path(r"C:\A", r"C:\OSP\bin") == r"C:\A"
    assert osp_setup.remove_path(r"C:\OSP\bin", r"C:\OSP\bin") == ""


def test_remove_path_keeps_remaining_segments_verbatim():
    existing = r"C:\A ;C:\A ;C:\A\\;C:\OSP\bin;"
    assert osp_setup.remove_path(existing, r"C:\OSP\BIN") == r"C:\A ;C:\A ;C:\A\\"


def test_write_shims_quotes_paths_and_forwards_args(tmp_path):
    install = tmp_path / "OSP"
    install.mkdir()
    written = osp_setup.write_shims(install / "bin", install)

    assert {path.name for path in written} == {
        "osp.cmd",
        "python.cmd",
        "osp-uninstall.cmd",
    }
    osp_cmd = (install / "bin" / "osp.cmd").read_text(encoding="utf-8")
    venv_python = install / ".venv" / "Scripts" / "python.exe"
    cli = install / "cli" / "osp.py"
    assert f'"{venv_python}"' in osp_cmd
    assert f'"{cli}"' in osp_cmd
    assert "%*" in osp_cmd

    python_cmd = (install / "bin" / "python.cmd").read_text(encoding="utf-8")
    bundled = install / "payload" / "python" / "python.exe"
    assert f'"{bundled}"' in python_cmd
    assert "%*" in python_cmd

    uninstall_cmd = (install / "bin" / "osp-uninstall.cmd").read_text(encoding="utf-8")
    assert "uninstall" in uninstall_cmd
    assert "%*" in uninstall_cmd


def test_copy_payload_copies_assets_and_skips_caches(tmp_path):
    payload = make_payload(tmp_path / "build" / "payload")
    cache = payload / "server" / "__pycache__"
    cache.mkdir()
    (cache / "stale.pyc").write_text("", encoding="utf-8")
    (payload / "server" / "stale.pyc").write_text("", encoding="utf-8")

    install = tmp_path / "install"
    written = osp_setup.copy_payload(payload, install)

    assert (install / "server" / "marker.txt").is_file()
    assert (install / "console" / "dist" / "marker.txt").is_file()
    assert (install / "cli" / "marker.txt").is_file()
    assert (install / "payload" / "node.exe").is_file()
    assert not (install / "server" / "__pycache__").exists()
    assert not (install / "server" / "stale.pyc").exists()
    assert written


def test_copy_payload_rejects_a_missing_asset(tmp_path):
    payload = tmp_path / "payload"
    payload.mkdir()
    with pytest.raises(osp_setup.SetupError):
        osp_setup.copy_payload(payload, tmp_path / "install")


def test_install_without_venv_writes_runtime_files(tmp_path, memory_registry):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"

    report = osp_setup.install(
        install,
        payload,
        "9.9.9",
        port=6123,
        add_path=False,
        skip_venv=True,
    )

    runtime = json.loads((install / "runtime.json").read_text(encoding="utf-8"))
    assert runtime == {
        "version": "9.9.9",
        "port": 6123,
        "python": str(install / ".venv" / "Scripts" / "python.exe"),
    }
    registry = json.loads((install / "projects.json").read_text(encoding="utf-8"))
    assert registry == {"version": 1, "projects": []}

    assert (install / "bin" / "osp.cmd").is_file()
    assert (install / "bin" / "python.cmd").is_file()
    assert (install / "bin" / "node.exe").is_file()
    assert (install / "bin" / "uv.exe").is_file()
    assert list((install / ".venv").rglob("fastapi/__init__.py"))

    assert report["path_added"] is False
    assert Path(report["install"]) == install.resolve()
    assert ".venv" in report["venv"]
    assert report["port"] == 6123
    assert report["files"]

    # add_path=False leaves the user PATH alone; the uninstall key is in memory.
    assert osp_setup.read_user_path() == ""
    assert osp_setup.read_uninstall_key()["DisplayVersion"] == "9.9.9"


def test_reinstall_never_renames_install_root(tmp_path, monkeypatch, memory_registry):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    replacements = []
    real_replace = osp_setup.os.replace

    def record_replace(source, target):
        replacements.append((Path(source).resolve(), Path(target).resolve()))
        return real_replace(source, target)

    monkeypatch.setattr(osp_setup.os, "replace", record_replace)
    osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    assert all(
        install.resolve() not in (source, target) for source, target in replacements
    )
    assert list(tmp_path.glob(".osp-install-*")) == []


def test_reinstall_keeps_complete_sibling_backup_until_payload_copy(
    tmp_path, monkeypatch, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    (install / "server" / "legacy.py").write_text("legacy", encoding="utf-8")
    (install / "user-data.txt").write_text("keep me", encoding="utf-8")
    before = file_snapshot(install)
    backups = []
    backup_states = []
    real_copytree = osp_setup.shutil.copytree
    real_copy_payload = osp_setup.copy_payload

    def record_backup(source, target, *args, **kwargs):
        result = real_copytree(source, target, *args, **kwargs)
        if Path(source).resolve() == install.resolve():
            backups.append(Path(target))
        return result

    def check_backup(payload_dir, target, *args, **kwargs):
        if backups:
            backup_states.append(file_snapshot(backups[0]) == before)
        return real_copy_payload(payload_dir, target, *args, **kwargs)

    monkeypatch.setattr(osp_setup.shutil, "copytree", record_backup)
    monkeypatch.setattr(osp_setup, "copy_payload", check_backup)
    osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    assert len(backups) == 1
    backup = backups[0]
    assert backup.parent.parent == tmp_path
    assert backup.parent.name.startswith(".osp-install-")
    assert backup_states == [True]


def test_reinstall_creates_venv_in_install_root_after_payload_copy(
    tmp_path, monkeypatch, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    events = []
    real_copy_payload = osp_setup.copy_payload

    def record_copy(payload_dir, target, *args, **kwargs):
        result = real_copy_payload(payload_dir, target, *args, **kwargs)
        events.append(("copy", Path(target).resolve()))
        return result

    def fake_create_venv(target, uv_exe, base_python):
        events.append(("venv", Path(target).resolve()))
        return osp_setup.venv_python(target)

    monkeypatch.setattr(osp_setup, "copy_payload", record_copy)
    monkeypatch.setattr(osp_setup, "create_venv", fake_create_venv)
    osp_setup.install(install, payload, "2.0.0", add_path=False)

    assert events == [
        ("copy", install.resolve()),
        ("venv", install.resolve()),
    ]


def test_reinstall_overwrites_payload_and_keeps_project_registry(
    tmp_path, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    registry = {
        "version": 1,
        "projects": [{"id": "my-app", "name": "My App", "root": "C:/my-app"}],
    }
    (install / "projects.json").write_text(json.dumps(registry), encoding="utf-8")
    (payload / "server" / "marker.txt").write_text("updated", encoding="utf-8")

    osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    assert (install / "server" / "marker.txt").read_text(encoding="utf-8") == "updated"
    assert json.loads((install / "projects.json").read_text(encoding="utf-8")) == registry


def test_reinstall_preserves_custom_port_unless_explicitly_replaced(
    tmp_path, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(
        install, payload, "1.0.0", port=7123, add_path=False, skip_venv=True
    )

    report = osp_setup.install(
        install, payload, "2.0.0", add_path=False, skip_venv=True
    )

    runtime = json.loads((install / "runtime.json").read_text(encoding="utf-8"))
    assert runtime["port"] == 7123
    assert report["port"] == 7123

    report = osp_setup.install(
        install, payload, "3.0.0", port=8123, add_path=False, skip_venv=True
    )

    runtime = json.loads((install / "runtime.json").read_text(encoding="utf-8"))
    assert runtime["port"] == 8123
    assert report["port"] == 8123


def test_reinstall_removes_obsolete_managed_files_and_preserves_user_data(
    tmp_path, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    legacy = payload / "server" / "legacy.py"
    legacy.write_text("legacy", encoding="utf-8")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    registry = {
        "version": 1,
        "projects": [{"id": "my-app", "name": "My App", "root": "C:/my-app"}],
    }
    (install / "projects.json").write_text(json.dumps(registry), encoding="utf-8")
    (install / "user-data.txt").write_text("keep me", encoding="utf-8")

    legacy.unlink()
    osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    assert not (install / "server" / "legacy.py").exists()
    assert json.loads((install / "projects.json").read_text(encoding="utf-8")) == registry
    assert (install / "user-data.txt").read_text(encoding="utf-8") == "keep me"


def test_reinstall_replaces_managed_fallback_executables(tmp_path, memory_registry):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)

    (payload / "payload" / "node.exe").write_text("node-v2", encoding="utf-8")
    (payload / "payload" / "uv.exe").write_text("uv-v2", encoding="utf-8")
    osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    assert (install / "bin" / "node.exe").read_text(encoding="utf-8") == "node-v2"
    assert (install / "bin" / "uv.exe").read_text(encoding="utf-8") == "uv-v2"


def test_reinstall_recreates_venv_and_refreshes_vendor_packages(
    tmp_path, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    vendor = payload / "payload" / "vendor"
    (vendor / "fastapi" / "__init__.py").write_text("old", encoding="utf-8")
    legacy = vendor / "legacy_package"
    legacy.mkdir()
    (legacy / "__init__.py").write_text("legacy", encoding="utf-8")
    uv = shutil.which("uv")
    assert uv is not None

    osp_setup.install(
        install,
        payload,
        "1.0.0",
        add_path=False,
        uv_exe=uv,
        base_python=sys.executable,
    )
    site_packages = osp_setup.site_packages_dir(install)
    assert (site_packages / "legacy_package" / "__init__.py").is_file()
    registry = {
        "version": 1,
        "projects": [{"id": "my-app", "name": "My App", "root": "C:/my-app"}],
    }
    (install / "projects.json").write_text(json.dumps(registry), encoding="utf-8")
    (install / "user-data.txt").write_text("keep me", encoding="utf-8")

    shutil.rmtree(legacy)
    (vendor / "fastapi" / "__init__.py").write_text("new", encoding="utf-8")
    (vendor / "fastapi" / "new_module.py").write_text("new module", encoding="utf-8")
    osp_setup.install(
        install,
        payload,
        "2.0.0",
        add_path=False,
        uv_exe=uv,
        base_python=sys.executable,
    )

    assert not (site_packages / "legacy_package").exists()
    assert (site_packages / "fastapi" / "__init__.py").read_text(
        encoding="utf-8"
    ) == "new"
    assert (site_packages / "fastapi" / "new_module.py").read_text(
        encoding="utf-8"
    ) == "new module"
    assert json.loads((install / "projects.json").read_text(encoding="utf-8")) == registry
    assert (install / "user-data.txt").read_text(encoding="utf-8") == "keep me"


def test_failed_reinstall_leaves_the_previous_install_unchanged(
    tmp_path, monkeypatch, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    registry = {
        "version": 1,
        "projects": [{"id": "my-app", "name": "My App", "root": "C:/my-app"}],
    }
    (install / "projects.json").write_text(json.dumps(registry), encoding="utf-8")
    (install / "user-data.txt").write_text("keep me", encoding="utf-8")
    before = {
        path.relative_to(install).as_posix(): path.read_bytes()
        for path in install.rglob("*")
        if path.is_file()
    }
    (payload / "server" / "marker.txt").write_text("updated", encoding="utf-8")
    failed_source = payload / "console" / "dist" / "marker.txt"
    real_copy = osp_setup.shutil.copy2

    def fail_second_asset(source, target, *args, **kwargs):
        if Path(source) == failed_source:
            raise OSError("simulated reinstall copy failure")
        return real_copy(source, target, *args, **kwargs)

    monkeypatch.setattr(osp_setup.shutil, "copy2", fail_second_asset)
    with pytest.raises(OSError, match="simulated reinstall copy failure"):
        osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    after = {
        path.relative_to(install).as_posix(): path.read_bytes()
        for path in install.rglob("*")
        if path.is_file()
    }
    assert after == before
    assert list(tmp_path.glob(".osp-install-*")) == []


def test_failed_venv_reinstall_restores_files_and_cleans_workspace(
    tmp_path, monkeypatch, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    (install / "server" / "legacy.py").write_text("legacy", encoding="utf-8")
    (install / "user-data.txt").write_text("keep me", encoding="utf-8")
    before = file_snapshot(install)
    (payload / "server" / "marker.txt").write_text("updated", encoding="utf-8")

    def fail_create_venv(*args):
        raise OSError("simulated reinstall venv failure")

    monkeypatch.setattr(osp_setup, "create_venv", fail_create_venv)
    with pytest.raises(OSError, match="simulated reinstall venv failure"):
        osp_setup.install(install, payload, "2.0.0", add_path=False)

    assert file_snapshot(install) == before
    assert list(tmp_path.glob(".osp-install-*")) == []


def test_incomplete_backup_is_not_used_for_recovery(
    tmp_path, monkeypatch, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)
    before = file_snapshot(install)
    real_copytree = osp_setup.shutil.copytree

    def fail_backup(source, target, *args, **kwargs):
        if Path(source).resolve() == install.resolve():
            target = Path(target)
            target.mkdir(parents=True, exist_ok=True)
            (target / "partial.txt").write_text("partial", encoding="utf-8")
            raise OSError("simulated backup failure")
        return real_copytree(source, target, *args, **kwargs)

    monkeypatch.setattr(osp_setup.shutil, "copytree", fail_backup)
    with pytest.raises(OSError, match="simulated backup failure"):
        osp_setup.install(install, payload, "2.0.0", add_path=False, skip_venv=True)

    assert file_snapshot(install) == before
    assert list(tmp_path.glob(".osp-install-*")) == []


def test_install_uses_the_nested_bundle_for_uv_and_python(
    tmp_path, monkeypatch, memory_registry
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    calls = {}

    def fake_create_venv(install_root, uv_exe, base_python):
        calls["install"] = Path(install_root)
        calls["uv"] = Path(uv_exe)
        calls["python"] = Path(base_python)
        return Path(install_root) / ".venv" / "Scripts" / "python.exe"

    monkeypatch.setattr(osp_setup, "create_venv", fake_create_venv)

    osp_setup.install(install, payload, "1.0.0", add_path=False)

    bundle = payload.resolve() / "payload"
    assert calls["uv"] == bundle / "uv.exe"
    assert calls["python"] == bundle / "python" / "python.exe"


def test_install_appends_the_bin_directory_once(tmp_path, memory_registry):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"

    first = osp_setup.install(install, payload, "1.0.0", add_path=True, skip_venv=True)
    second = osp_setup.install(install, payload, "1.0.0", add_path=True, skip_venv=True)

    assert first["path_added"] is True
    assert second["path_added"] is False
    assert osp_setup.read_user_path() == str(install.resolve() / "bin")


def test_registry_backend_round_trips_in_memory(tmp_path, memory_registry):
    assert osp_setup.read_user_path() == ""
    osp_setup.write_user_path(r"C:\A")
    assert osp_setup.read_user_path() == r"C:\A"

    assert osp_setup.read_uninstall_key() is None
    osp_setup.write_uninstall_key(tmp_path / "OSP", "1.2.3")
    key = osp_setup.read_uninstall_key()
    assert key["DisplayName"] == "OSP"
    assert key["DisplayVersion"] == "1.2.3"
    assert key["InstallLocation"] == str(tmp_path / "OSP")

    osp_setup.delete_uninstall_key()
    assert osp_setup.read_uninstall_key() is None


def test_uninstall_removes_tree_and_path_entry_keeps_project(
    tmp_path, memory_registry, no_role_server
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    project = tmp_path / "my-app"
    project.mkdir()
    (project / "keep.txt").write_text("keep", encoding="utf-8")

    osp_setup.install(install, payload, "1.0.0", add_path=True, skip_venv=True)
    entry = install.resolve() / "bin"
    assert str(entry) in osp_setup.read_user_path()

    report = osp_setup.uninstall(install)

    assert report["removed"] is True
    assert report["path_removed"] is True
    assert report["cleanup"] is None
    assert not install.exists()
    assert (project / "keep.txt").is_file()
    assert osp_setup.read_user_path() == ""
    assert osp_setup.read_uninstall_key() is None


def test_uninstall_can_defer_the_tree_to_a_cleanup_script(
    tmp_path, memory_registry, no_role_server
):
    payload = make_payload(tmp_path / "payload")
    install = tmp_path / "OSP"
    osp_setup.install(install, payload, "1.0.0", add_path=False, skip_venv=True)

    report = osp_setup.uninstall(install, defer_tree=True)

    assert report["removed"] is False
    assert install.is_dir()

    cleanup = Path(report["cleanup"])
    assert cleanup.parent == Path(tempfile.gettempdir())
    assert cleanup.name.startswith("osp-cleanup-")
    assert cleanup.suffix == ".cmd"

    text = cleanup.read_text(encoding="utf-8")
    assert str(install.resolve()) in text
    assert "for /l %%i in (1,1,30)" in text
    assert "rmdir /s /q" in text
    assert "exit /b 0" in text
    assert "exit /b 1" in text

    cleanup.unlink()


def test_uninstall_waits_for_role_server_before_deregistration_and_deletion(
    tmp_path, monkeypatch, memory_registry
):
    install = tmp_path / "OSP"
    install.mkdir()
    (install / "marker.txt").write_text("keep until stopped", encoding="utf-8")
    (install / "runtime.json").write_text(
        json.dumps({"port": 6123}), encoding="utf-8"
    )
    osp_setup.write_uninstall_key(install, "1.0.0")
    events = []
    health_checks = 0

    def fake_urlopen(request, timeout):
        nonlocal health_checks
        if request.full_url.endswith("/api/shutdown"):
            assert request.get_method() == "POST"
            events.append("shutdown")
            return FakeResponse({})

        assert request.full_url.endswith("/api/health")
        health_checks += 1
        if health_checks == 1:
            events.append("healthy")
            return FakeResponse({"status": "ok"})
        events.append("down")
        raise urllib.error.URLError("connection refused")

    def record_delete_key():
        events.append("deregistered")
        real_delete_key()

    def record_rmtree(path):
        events.append("deleted")
        return real_rmtree(path)

    real_delete_key = osp_setup.delete_uninstall_key
    real_rmtree = osp_setup.shutil.rmtree
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(time, "sleep", lambda seconds: events.append("wait"))
    monkeypatch.setattr(osp_setup, "delete_uninstall_key", record_delete_key)
    monkeypatch.setattr(osp_setup.shutil, "rmtree", record_rmtree)

    report = osp_setup.uninstall(install, remove_path_entry=False)

    assert report["removed"] is True
    assert events == [
        "shutdown",
        "healthy",
        "wait",
        "down",
        "deregistered",
        "deleted",
    ]


def test_uninstall_stop_failure_preserves_path_registry_and_tree(
    tmp_path, monkeypatch, memory_registry
):
    install = tmp_path / "OSP"
    install.mkdir()
    marker = install / "marker.txt"
    marker.write_text("preserve", encoding="utf-8")
    (install / "runtime.json").write_text(
        json.dumps({"port": 6123}), encoding="utf-8"
    )
    path_entry = str(install.resolve() / "bin")
    osp_setup.write_user_path(path_entry)
    osp_setup.write_uninstall_key(install, "1.0.0")
    now = [0.0]

    def fake_urlopen(request, timeout):
        if request.full_url.endswith("/api/shutdown"):
            return FakeResponse({})
        return FakeResponse({"status": "ok"})

    def advance_clock(seconds):
        now[0] += 6.0

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(time, "monotonic", lambda: now[0])
    monkeypatch.setattr(time, "sleep", advance_clock)

    with pytest.raises(osp_setup.SetupError, match="role server did not stop"):
        osp_setup.uninstall(install)

    assert marker.read_text(encoding="utf-8") == "preserve"
    assert osp_setup.read_user_path() == path_entry
    assert osp_setup.read_uninstall_key()["DisplayVersion"] == "1.0.0"


def test_uninstall_reports_tree_cleanup_failure(
    tmp_path, monkeypatch, memory_registry, no_role_server
):
    install = tmp_path / "OSP"
    install.mkdir()
    marker = install / "marker.txt"
    marker.write_text("still here", encoding="utf-8")

    def fail_cleanup(path):
        raise OSError("simulated cleanup failure")

    monkeypatch.setattr(osp_setup.shutil, "rmtree", fail_cleanup)

    with pytest.raises(
        osp_setup.SetupError, match="cleanup failed.*simulated cleanup failure"
    ):
        osp_setup.uninstall(install, remove_path_entry=False)

    assert marker.read_text(encoding="utf-8") == "still here"


def test_wire_project_reuses_osp_install(tmp_path, monkeypatch):
    install = tmp_path / "OSP"
    install.mkdir()
    target = tmp_path / "my-app"
    target.mkdir()
    calls = {}

    def fake_install(**kwargs):
        calls.update(kwargs)
        return {"project": {"id": "my-app", "root": str(target)}, "runtime": str(install)}

    monkeypatch.setattr(osp_install, "install", fake_install)

    report = osp_setup.wire_project(
        install, target, agent="trae", agent_plugin=False
    )

    assert Path(calls["target"]) == target
    assert Path(calls["runtime_dir"]) == install.resolve()
    assert calls["python"] == sys.executable
    assert calls["agent"] == "trae"
    assert calls["agent_home"] is None
    assert calls["agent_plugin"] is False
    assert calls["venv"] is False
    assert calls["hooks"] is True
    assert "host" not in calls
    assert "plugin" not in calls
    assert Path(calls["repo"]) == install.resolve()
    assert report["project_id"] == "my-app"


def test_default_install_dir_is_per_user():
    directory = osp_setup.default_install_dir()
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
        assert directory == Path(base) / "Programs" / "OSP"
    else:
        assert directory == Path.home() / ".local" / "share" / "OSP"
