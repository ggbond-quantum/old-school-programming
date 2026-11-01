"""One shipped version constant: pyproject, server, package, frozen installer."""

import json
import tomllib
from pathlib import Path

from scripts import osp_install, osp_package, osp_setup_gui
from scripts.version import VERSION

REPO = Path(__file__).resolve().parents[1]


def test_versions_are_unified_across_surfaces():
    from server import app

    pyproject = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO / "uv.lock").read_text(encoding="utf-8"))
    lock_package = next(
        package for package in lock["package"] if package["name"] == "osp-role-server"
    )

    assert pyproject["project"]["version"] == "0.2.0"
    assert lock_package["version"] == "0.2.0"
    assert app.VERSION == "0.2.0"
    assert VERSION == "0.2.0"
    assert osp_package.VERSION == VERSION


def test_read_version_uses_the_shipped_constant_without_pyproject(tmp_path):
    runtime = tmp_path / "runtime"
    scripts = runtime / "scripts"
    scripts.mkdir(parents=True)
    (scripts / "version.py").write_text('VERSION = "0.2.0"\n', encoding="utf-8")
    (runtime / "runtime.json").write_text(
        json.dumps({"version": "0.1.0", "port": 6677, "python": "python"}),
        encoding="utf-8",
    )

    assert osp_install.read_version(runtime) == VERSION


def test_read_version_prefers_pyproject_when_present(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "9.9.9"\n', encoding="utf-8"
    )

    assert osp_install.read_version(repo) == "9.9.9"


def test_frozen_installer_falls_back_to_the_shipped_constant(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(osp_setup_gui, "ROOT", tmp_path)

    assert osp_setup_gui.app_version() == VERSION
