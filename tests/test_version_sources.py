"""One shipped version constant across the remaining source surfaces."""

import tomllib
from pathlib import Path

from scripts import osp_install, osp_package
from scripts.version import VERSION

REPO = Path(__file__).resolve().parents[1]


def test_versions_are_unified_across_surfaces():
    pyproject = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO / "uv.lock").read_text(encoding="utf-8"))
    name = pyproject["project"]["name"]
    lock_package = next(
        package for package in lock["package"] if package["name"] == name
    )

    assert pyproject["project"]["version"] == "0.4.2"
    assert lock_package["version"] == "0.4.2"
    assert VERSION == "0.4.2"
    assert osp_package.VERSION == VERSION
    assert osp_install.read_version(REPO) == VERSION


def test_read_version_falls_back_to_the_shipped_constant(tmp_path):
    runtime = tmp_path / "runtime"
    scripts = runtime / "scripts"
    scripts.mkdir(parents=True)
    (scripts / "version.py").write_text('VERSION = "0.4.2"\n', encoding="utf-8")

    assert osp_install.read_version(runtime) == VERSION
