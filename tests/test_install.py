"""Project wiring tests: hooks + Git commit gate, no runtime or server."""

import json
import subprocess
from pathlib import Path

import pytest

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]


def git_repo(path):
    path.mkdir(parents=True)
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)
    return path


def test_install_wires_host_hooks_and_git_gate(tmp_path):
    target = git_repo(tmp_path / "project")

    result = osp_install.install(target, repo=REPO, seed_roles=False)

    assert result["verification"]["ok"] is True
    hooks = json.loads((target / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    commands = [
        hook["command"]
        for groups in hooks["hooks"].values()
        for group in groups
        for hook in group.get("hooks", [])
    ]
    assert commands
    assert all("scripts/osp_hook.py" in command for command in commands)
    assert (target / ".osp" / "config.json").is_file()
    for name in ("pre-commit", "commit-msg", "post-commit"):
        body = (target / ".git" / "hooks" / name).read_text(encoding="utf-8")
        assert "OSP commit gate" in body
        assert "osp_commit_gate.py" in body


def test_install_preserves_user_hooks_and_is_idempotent(tmp_path):
    target = git_repo(tmp_path / "project")
    path = target / ".trae" / "hooks.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "version": 1,
        "hooks": {
            "SessionStart": [
                {"hooks": [{"type": "command", "command": "echo user", "timeout": 5}]}
            ]
        },
    }), encoding="utf-8")

    osp_install.install(target, repo=REPO, seed_roles=False)
    osp_install.install(target, repo=REPO, seed_roles=False)

    hooks = json.loads(path.read_text(encoding="utf-8"))
    session = hooks["hooks"]["SessionStart"]
    commands = [
        hook["command"] for group in session for hook in group.get("hooks", [])
    ]
    assert "echo user" in commands
    assert sum("scripts/osp_hook.py" in command for command in commands) == 1


def test_install_skips_git_hooks_without_a_repository(tmp_path):
    target = tmp_path / "plain"
    target.mkdir()

    result = osp_install.install(target, repo=REPO, seed_roles=False)

    assert any("git" in action.lower() for action in result["actions"])
    assert not (target / ".git" / "hooks").exists()
    assert not (target / ".git").exists()


def test_install_seeds_missing_roles_without_copying_worklogs(tmp_path):
    target = git_repo(tmp_path / "project")
    # Self-contained bundle copy: the source worklog carries a sentinel so the
    # test never depends on this repo's own worklog being non-empty.
    bundle = tmp_path / "bundle"
    (bundle / "roles" / "engineer").mkdir(parents=True)
    (bundle / "roles" / "engineer" / "SOUL.md").write_text(
        "# Engineer\n", encoding="utf-8")
    source_worklog = bundle / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    source_worklog.parent.mkdir(parents=True)
    source_worklog.write_text('{"event": "sentinel"}\n', encoding="utf-8")

    result = osp_install.install(
        target, repo=bundle, seed_roles=True, hooks=False)

    engineer = target / "roles" / "engineer"
    assert (engineer / "SOUL.md").is_file()
    assert not (engineer / "SKILL.md").exists()
    worklog = target / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    assert worklog.read_text(encoding="utf-8") == ""
    assert "engineer" in result["seeded_roles"]
    assert source_worklog.stat().st_size > 0


def test_uninstall_keeps_roles_docs_and_board(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    target = git_repo(tmp_path / "project")
    osp_install.install(target, repo=REPO, seed_roles=False)
    (target / "roles" / "engineer").mkdir(parents=True)
    (target / "roles" / "engineer" / "SOUL.md").write_text(
        "# Engineer\n", encoding="utf-8")
    (target / ".osp" / "roles" / "engineer").mkdir(parents=True)
    (target / ".osp" / "roles" / "engineer" / "worklog.jsonl").write_text(
        "{}\n", encoding="utf-8")
    (target / "docs").mkdir()
    (target / "docs" / "spec.md").write_text("# spec\n", encoding="utf-8")
    (target / ".osp" / "kanban.md").write_text("# board\n", encoding="utf-8")

    result = osp_install.uninstall(target, repo=REPO)

    assert result["removed"]
    assert (target / "roles" / "engineer" / "SOUL.md").is_file()
    assert (target / ".osp" / "roles" / "engineer" / "worklog.jsonl").is_file()
    assert (target / "docs" / "spec.md").is_file()
    assert (target / ".osp" / "kanban.md").is_file()
    hooks = json.loads((target / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    commands = [
        hook["command"]
        for groups in hooks.get("hooks", {}).values()
        for group in groups
        for hook in group.get("hooks", [])
    ]
    assert not any("osp_hook.py" in command for command in commands)


def test_dry_run_changes_nothing(tmp_path):
    target = git_repo(tmp_path / "project")

    result = osp_install.install(target, repo=REPO, dry_run=True, seed_roles=False)

    assert result["dry_run"] is True
    assert not (target / ".trae" / "hooks.json").exists()
    assert not (target / ".osp" / "config.json").exists()
