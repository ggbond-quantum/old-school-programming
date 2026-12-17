"""One shipped version constant across the remaining source surfaces."""

import tomllib
from pathlib import Path

from scripts import osp_install
from scripts.version import VERSION

REPO = Path(__file__).resolve().parents[1]


def test_versions_are_unified_across_surfaces():
    pyproject = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO / "uv.lock").read_text(encoding="utf-8"))
    name = pyproject["project"]["name"]
    lock_package = next(
        package for package in lock["package"] if package["name"] == name
    )

    assert (
        pyproject["project"]["version"]
        == lock_package["version"]
        == VERSION
        == osp_install.read_version(REPO)
    )


def test_read_version_reads_the_runtime_version_file(tmp_path):
    runtime = tmp_path / "runtime"
    scripts = runtime / "scripts"
    scripts.mkdir(parents=True)
    (scripts / "version.py").write_text('VERSION = "9.9.9"\n', encoding="utf-8")

    assert osp_install.read_version(runtime) == "9.9.9"


def test_read_version_falls_back_to_the_shipped_constant(tmp_path):
    runtime = tmp_path / "runtime"
    (runtime / "scripts").mkdir(parents=True)  # no version.py, no pyproject.toml

    assert osp_install.read_version(runtime) == VERSION
