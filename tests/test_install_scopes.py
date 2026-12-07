"""K77 — installer native scopes and hook tests (RED first)."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]


def git_repo(path):
    path.mkdir(parents=True)
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)
    return path


def _commands(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [hook["command"]
            for groups in data.get("hooks", {}).values()
            for group in groups
            for hook in group.get("hooks", [])]


def test_user_scope_writes_no_project_state(tmp_path):
    target = tmp_path / "plain"
    target.mkdir()

    result = osp_install.install(target, repo=REPO, scope="user", seed_roles=False)

    assert result["scope"] == "user"
    assert not (target / ".osp").exists()
    assert not (target / ".trae").exists()
    assert not (target / ".git").exists()


def test_user_scope_hooks_require_the_flag(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / ".trae").mkdir(parents=True)
    target = tmp_path / "plain"
    target.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)

    osp_install.install(target, repo=REPO, scope="user", agents=["trae"],
                        seed_roles=False)
    assert not (home / ".trae" / "hooks.json").exists()

    result = osp_install.install(target, repo=REPO, scope="user", agents=["trae"],
                                 user_hooks=True, seed_roles=False)
    path = home / ".trae" / "hooks.json"
    assert path.is_file()
    assert any("--user-scope" in command for command in _commands(path))
    assert result["user_hooks"]
    assert not (target / ".osp").exists()


def test_user_scope_records_a_user_manifest(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / ".trae").mkdir(parents=True)
    (home / ".trae-cn").mkdir(parents=True)
    target = tmp_path / "plain"
    target.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)

    osp_install.install(target, repo=REPO, scope="user", agents=["trae"],
                        user_hooks=True, seed_roles=False)

    manifest = json.loads(
        (home / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert manifest["scope"] == "user"
    assert manifest["user_hooks"] == [
        (home / ".trae" / "hooks.json").as_posix(),
        (home / ".trae-cn" / "hooks.json").as_posix(),
    ]


def test_uninstall_removes_recorded_user_hooks(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / ".trae").mkdir(parents=True)
    user_path = home / ".trae" / "hooks.json"
    user_path.write_text(json.dumps({
        "version": 1,
        "hooks": {"SessionStart": [
            {"hooks": [{"type": "command", "command": "echo user",
                        "timeout": 5}]}
        ]},
    }), encoding="utf-8")
    target = tmp_path / "plain"
    target.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)

    osp_install.install(target, repo=REPO, scope="user", agents=["trae"],
                        user_hooks=True, seed_roles=False)
    result = osp_install.uninstall(target, repo=REPO)

    data = json.loads(user_path.read_text(encoding="utf-8"))
    commands = [hook["command"] for groups in data["hooks"].values()
                for group in groups for hook in group.get("hooks", [])]
    assert commands == ["echo user"]
    assert not (home / ".osp" / "install.json").exists()
    assert any(path.endswith("hooks.json") for path in result["removed"])


def test_user_only_host_refuses_project_scope(tmp_path):
    target = tmp_path / "plain"
    target.mkdir()

    with pytest.raises(osp_install.InstallError) as exc:
        osp_install.install(target, repo=REPO, agents=["kimi"], scope="project",
                            seed_roles=False)

    assert "user-only" in str(exc.value)
    assert not (target / ".osp").exists()


def test_plugin_native_host_is_not_double_wired(tmp_path):
    target = git_repo(tmp_path / "project")

    osp_install.install(target, repo=REPO, agents=["claude"], seed_roles=False)

    assert not (target / ".claude" / "settings.json").exists()
    manifest = json.loads(
        (target / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert manifest["agents"] == ["claude"]
    assert manifest["hooks"] == []
    assert "claude" in manifest["plugin_native"]


def test_multiple_installer_hosts_are_written(tmp_path):
    target = git_repo(tmp_path / "project")

    osp_install.install(target, repo=REPO, agents=["trae", "codex"],
                        seed_roles=False)

    assert (target / ".trae" / "hooks.json").is_file()
    assert (target / ".codex" / "hooks.json").is_file()
    manifest = json.loads(
        (target / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert len(manifest["hooks"]) == 2


def test_duplicate_osp_hooks_are_not_added(tmp_path):
    target = git_repo(tmp_path / "project")
    path = target / ".trae" / "hooks.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "version": 1,
        "hooks": {"SessionStart": [{"hooks": [{
            "type": "command", "command": "python scripts/osp_hook.py"}]}]},
    }), encoding="utf-8")

    osp_install.install(target, repo=REPO, agents=["trae"], seed_roles=False)

    data = json.loads(path.read_text(encoding="utf-8"))
    for groups in data["hooks"].values():
        commands = [hook["command"] for group in groups
                    for hook in group.get("hooks", [])]
        assert sum("osp_hook.py" in command for command in commands) <= 1


def test_roles_are_not_seeded_by_default(tmp_path):
    target = git_repo(tmp_path / "project")

    osp_install.install(target, repo=REPO, agents=["trae"], seed_roles=False)

    assert not (target / "roles").exists()


def test_claude_plugin_native_hook_manifest_exists():
    data = json.loads(
        (REPO / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    commands = [hook["command"] for groups in data["hooks"].values()
                for group in groups for hook in group.get("hooks", [])]
    assert commands
    assert all("${CLAUDE_PLUGIN_ROOT}/scripts/osp_hook.py" in command
               for command in commands)


def _run_hook(args, payload, cwd):
    env = os.environ.copy()
    for key in ("TRAE_PROJECT_DIR", "CLAUDE_PROJECT_DIR"):
        env.pop(key, None)
    proc = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "osp_hook.py")] + list(args),
        input=json.dumps(payload), capture_output=True, text=True,
        encoding="utf-8", cwd=str(cwd), env=env,
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout.strip()


def test_user_scope_hook_is_inert_without_config(tmp_path):
    project = tmp_path / "project"
    project.mkdir()

    out = _run_hook(["--user-scope"],
                    {"hook_event_name": "SessionStart", "cwd": str(project)},
                    tmp_path)

    assert out == ""


def test_user_scope_hook_acts_when_project_is_initialized(tmp_path):
    project = tmp_path / "project"
    (project / ".osp").mkdir(parents=True)
    (project / ".osp" / "config.json").write_text("{}", encoding="utf-8")

    out = _run_hook(["--user-scope"],
                    {"hook_event_name": "SessionStart", "cwd": str(project)},
                    tmp_path)

    assert "[OSP]" in out
    assert "OSP_ROOT" in out
