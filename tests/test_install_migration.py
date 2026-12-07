"""K78 — legacy plugin detection and safe removal tests."""

from pathlib import Path

import pytest

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]


def _legacy(home):
    path = (home / ".trae-cn" / "plugins" / "local"
            / "old-school-programming" / "0.2.1")
    path.mkdir(parents=True)
    return path.parent


def test_detects_only_osp_legacy_dirs(tmp_path, monkeypatch):
    home = tmp_path / "home"
    legacy = _legacy(home)
    other = home / ".trae-cn" / "plugins" / "local" / "other" / "1.0"
    other.mkdir(parents=True)
    monkeypatch.setattr(Path, "home", lambda: home)

    found = osp_install.detect_legacy_plugins()

    assert legacy.resolve() in found
    assert all(path.name == "old-school-programming" for path in found)


def test_removal_requires_confirmation(tmp_path, monkeypatch):
    home = tmp_path / "home"
    legacy = _legacy(home)
    monkeypatch.setattr(Path, "home", lambda: home)

    with pytest.raises(osp_install.InstallError) as exc:
        osp_install.remove_legacy_plugins(osp_install.detect_legacy_plugins())

    assert "confirm-legacy-removal" in str(exc.value)
    assert legacy.exists()


def test_removal_with_confirmation(tmp_path, monkeypatch):
    home = tmp_path / "home"
    legacy = _legacy(home)
    monkeypatch.setattr(Path, "home", lambda: home)

    removed = osp_install.remove_legacy_plugins(
        osp_install.detect_legacy_plugins(), confirm=True)

    assert removed
    assert not legacy.exists()


def test_install_refuses_legacy_removal_without_confirmation(tmp_path, monkeypatch):
    home = tmp_path / "home"
    legacy = _legacy(home)
    target = tmp_path / "plain"
    target.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)

    with pytest.raises(osp_install.InstallError):
        osp_install.install(target, repo=REPO, scope="user",
                            remove_legacy_plugin=True, seed_roles=False)

    assert legacy.exists()


def test_install_removes_legacy_with_confirmation(tmp_path, monkeypatch):
    home = tmp_path / "home"
    legacy = _legacy(home)
    target = tmp_path / "plain"
    target.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)

    result = osp_install.install(
        target, repo=REPO, scope="user", remove_legacy_plugin=True,
        confirm_legacy_removal=True, seed_roles=False)

    assert result["removed_legacy"]
    assert not legacy.exists()
    assert not (target / ".osp").exists()
