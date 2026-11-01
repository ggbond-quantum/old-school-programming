"""Installer end-to-end: runtime copy, slim project surface, hooks, plugin, verify."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]
EVENTS = ("SessionStart", "PreToolUse", "PostToolUse", "Stop")


def fake_osp(tmp_path, monkeypatch) -> Path:
    """Put a runnable ``osp`` on PATH that points at this repo's CLI."""
    bin_dir = Path(tmp_path) / "bin"
    bin_dir.mkdir(exist_ok=True)
    cli = REPO / "cli" / "osp.py"
    if os.name == "nt":
        (bin_dir / "osp.cmd").write_text(
            f'@echo off\n"{sys.executable}" "{cli}" %*\n', encoding="utf-8"
        )
    else:
        shim = bin_dir / "osp"
        shim.write_text(
            f'#!/bin/sh\nexec "{sys.executable}" "{cli}" "$@"\n', encoding="utf-8"
        )
        shim.chmod(0o755)
    monkeypatch.setenv(
        "PATH", str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
    )
    return bin_dir


def run_install(target, runtime, **options):
    """Install one project with the test interpreter and no venv."""
    return osp_install.install(
        target=target,
        runtime_dir=runtime,
        port=options.pop("port", None),
        python=str(sys.executable),
        agent=options.pop("agent", "trae"),
        agent_home=options.pop("agent_home", None),
        agent_plugin=options.pop("agent_plugin", False),
        venv=False,
        hooks=options.pop("hooks", True),
        force=options.pop("force", False),
        upgrade=options.pop("upgrade", False),
        dry_run=options.pop("dry_run", False),
        repo=REPO,
    )


def hook_commands(hooks):
    """Every command string inside a hooks.json structure."""
    return [
        hook.get("command", "")
        for groups in hooks.get("hooks", {}).values()
        for group in groups
        for hook in group.get("hooks", [])
    ]


def project_files(root):
    """Every file under the project, relative and sorted."""
    return sorted(
        path.relative_to(root).as_posix()
        for path in Path(root).rglob("*")
        if path.is_file()
    )


def test_installer_wires_two_projects_into_one_runtime(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    beta = tmp_path / "beta"
    alpha.mkdir()
    beta.mkdir()

    user_hooks = {
        "version": 1,
        "hooks": {
            "SessionStart": [
                {"hooks": [{"type": "command", "command": "echo user"}]}
            ]
        },
    }
    (alpha / ".trae").mkdir(parents=True)
    (alpha / ".trae" / "hooks.json").write_text(
        json.dumps(user_hooks), encoding="utf-8"
    )

    first = run_install(alpha, runtime)
    second = run_install(beta, runtime)

    # 1. runtime copy + runtime.json at the pyproject version
    for name in (
        "server",
        "skills",
        "roles",
        "rules",
        "templates",
        "scripts",
        "cli",
    ):
        assert (runtime / name).is_dir(), name
    assert (runtime / "console" / "dist" / "index.html").is_file()
    runtime_json = json.loads((runtime / "runtime.json").read_text(encoding="utf-8"))
    assert runtime_json == {
        "version": "0.2.0",
        "port": 6677,
        "python": str(sys.executable),
    }

    # 2. one registry entry per project
    from server.projects import ProjectRegistry

    entries = ProjectRegistry(runtime).list()
    assert [entry["id"] for entry in entries] == ["alpha", "beta"]
    assert first["project"]["id"] == "alpha"
    assert second["project"]["id"] == "beta"

    # 3. .osp/config.json and the new manifest shape
    config_a = json.loads((alpha / ".osp" / "config.json").read_text(encoding="utf-8"))
    assert config_a["project_id"] == "alpha"
    assert Path(config_a["runtime_dir"]) == runtime.resolve()

    manifest = json.loads((alpha / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert manifest["agent"] == "trae"
    assert "host" not in manifest
    assert manifest["version"] == "0.2.0"
    assert Path(manifest["runtime_dir"]) == runtime.resolve()
    assert manifest["installed_at"]
    assert manifest["files"] == [".trae/hooks.json"]
    assert manifest["agent_plugin"] is False
    assert manifest["hook_verify"]["ok"] is True
    assert manifest["hook_verify"]["command"] == "osp hook"

    # 4. no project-local roles, scripts, or plugin copies
    assert not (alpha / "roles").exists()
    assert not (alpha / "scripts").exists()
    for name in ("commands", "skills", "rules", "templates", "roles", "scripts"):
        assert not (alpha / ".trae" / name).exists(), name

    # 5. hooks merge: user entry kept, literal `osp hook` on every event, backup
    merged = json.loads((alpha / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    commands = hook_commands(merged)
    assert "echo user" in commands
    for event in EVENTS:
        assert any(
            hook.get("command") == "osp hook"
            for group in merged["hooks"][event]
            for hook in group.get("hooks", [])
        ), event
    assert not any("osp_hook.py" in command for command in commands)
    assert len(list((alpha / ".trae").glob("hooks.json.bak-*"))) == 1

    beta_hooks = json.loads((beta / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    assert all(
        hook.get("command") == "osp hook"
        for groups in beta_hooks["hooks"].values()
        for group in groups
        for hook in group.get("hooks", [])
    )

    # 6. marked .gitignore block
    gitignore = (alpha / ".gitignore").read_text(encoding="utf-8")
    assert gitignore.count(osp_install.GITIGNORE_START) == 1
    assert ".osp/config.json" in gitignore


def test_project_tree_is_minimal(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, tmp_path / "runtime")

    assert project_files(alpha) == [
        ".gitignore",
        ".osp/config.json",
        ".osp/install.json",
        ".trae/hooks.json",
    ]


def test_install_without_hooks_wires_config_and_manifest_only(tmp_path):
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, tmp_path / "runtime", hooks=False)

    assert not (alpha / ".trae").exists()
    assert not (alpha / "roles").exists()
    assert not (alpha / "scripts").exists()
    config = json.loads((alpha / ".osp" / "config.json").read_text(encoding="utf-8"))
    assert config["project_id"] == "alpha"

    manifest = json.loads((alpha / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert manifest["files"] == []
    assert manifest["hook_verify"] == {"skipped": True}


def test_second_install_does_not_duplicate_the_hook_groups(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "alpha-runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, runtime)
    run_install(alpha, runtime)

    hooks = json.loads((alpha / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    for event in EVENTS:
        assert len(hooks["hooks"][event]) == 1, event
    assert (alpha / ".gitignore").read_text(encoding="utf-8").count(
        osp_install.GITIGNORE_START
    ) == 1

    from server.projects import ProjectRegistry

    assert len(ProjectRegistry(runtime).list()) == 1


def test_force_overwrites_a_local_runtime_edit(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, runtime)
    hook = runtime / "server" / "hooks.py"
    hook.write_text("local edit\n", encoding="utf-8")

    run_install(alpha, runtime)
    assert hook.read_text(encoding="utf-8") == "local edit\n"

    run_install(alpha, runtime, force=True)
    assert hook.read_text(encoding="utf-8") != "local edit\n"


def test_upgrade_refreshes_runtime_code_and_metadata_without_force(tmp_path):
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, runtime, hooks=False)
    hook = runtime / "server" / "hooks.py"
    hook.write_text("old runtime\n", encoding="utf-8")
    runtime_json = runtime / "runtime.json"
    metadata = json.loads(runtime_json.read_text(encoding="utf-8"))
    metadata["version"] = "0.0.1"
    runtime_json.write_text(json.dumps(metadata), encoding="utf-8")

    run_install(alpha, runtime, hooks=False, upgrade=True)

    assert hook.read_text(encoding="utf-8") == (REPO / "server" / "hooks.py").read_text(
        encoding="utf-8"
    )
    metadata = json.loads(runtime_json.read_text(encoding="utf-8"))
    assert metadata["version"] == osp_install.read_version(REPO)


def test_dry_run_reports_actions_without_writing(tmp_path):
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    result = run_install(alpha, tmp_path / "runtime", dry_run=True)

    assert result["actions"]
    assert not (tmp_path / "runtime").exists()
    assert not (alpha / ".trae").exists()
    assert not (alpha / ".osp").exists()
    assert not (alpha / ".gitignore").exists()
    assert not (alpha / "roles").exists()


def test_uninstall_removes_hooks_and_keeps_project_data(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()
    run_install(alpha, runtime)

    board = alpha / ".osp" / "kanban.md"
    board.write_text("# board\n", encoding="utf-8")
    docs = alpha / "docs"
    docs.mkdir()
    (docs / "keep.md").write_text("keep\n", encoding="utf-8")

    result = osp_install.uninstall(alpha)

    assert result["actions"]
    assert not (alpha / ".trae" / "hooks.json").exists()
    assert not (alpha / ".osp" / "config.json").exists()
    assert (docs / "keep.md").is_file()
    assert board.is_file()

    from server.projects import ProjectRegistry

    assert ProjectRegistry(runtime).list() == []


def test_install_replaces_a_legacy_osp_command_and_keeps_user_hooks(
    tmp_path, monkeypatch
):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()
    (alpha / ".trae").mkdir(parents=True)
    stale = {
        "version": 1,
        "hooks": {
            "SessionStart": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": 'python "C:\\old\\osp_hook.py"',
                            "timeout": 10,
                        }
                    ]
                }
            ],
            "UserPromptSubmit": [
                {"hooks": [{"type": "command", "command": "echo keep me"}]}
            ],
        },
    }
    (alpha / ".trae" / "hooks.json").write_text(json.dumps(stale), encoding="utf-8")

    run_install(alpha, runtime)

    merged = json.loads((alpha / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    commands = hook_commands(merged)
    assert 'python "C:\\old\\osp_hook.py"' not in commands
    assert "echo keep me" in commands
    assert "osp hook" in commands
    assert not any("osp_hook.py" in command for command in commands)
    assert len(list((alpha / ".trae").glob("hooks.json.bak-*"))) == 1


def test_install_cleans_legacy_managed_files_and_keeps_roles(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    legacy_role = alpha / "roles" / "engineer" / "role.toml"
    legacy_role.parent.mkdir(parents=True)
    legacy_role.write_text("[role]\nid = \"engineer\"\n", encoding="utf-8")

    legacy_files = (
        ".trae/skills/osp-board/SKILL.md",
        ".trae/rules/osp-core.md",
        ".trae/templates/spec.md",
        "scripts/osp_hook.py",
        "scripts/roleloader.mjs",
    )
    for name in legacy_files:
        path = alpha / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("legacy\n", encoding="utf-8")
    (alpha / ".trae" / "hooks.json").write_text(
        json.dumps({"version": 1, "hooks": {}}), encoding="utf-8"
    )
    (alpha / ".osp").mkdir()
    old_manifest = {
        "host": "trae",
        "version": "0.1.0",
        "runtime_dir": str(runtime),
        "installed_at": "2026-10-01T00:00:00+00:00",
        "files": sorted([*legacy_files, ".trae/hooks.json"]),
    }
    (alpha / ".osp" / "install.json").write_text(
        json.dumps(old_manifest), encoding="utf-8"
    )

    result = run_install(alpha, runtime)

    for name in legacy_files:
        assert not (alpha / name).exists(), name
    assert not (alpha / "scripts").exists()
    assert not (alpha / ".trae" / "skills").exists()
    assert legacy_role.is_file()
    assert (alpha / ".trae" / "hooks.json").is_file()
    assert "scripts/osp_hook.py" in result["removed"]
    assert "scripts/roleloader.mjs" in result["removed"]


def test_hook_verification_failure_is_loud_and_manifest_is_written(tmp_path, monkeypatch):
    empty = tmp_path / "empty-bin"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    with pytest.raises(osp_install.InstallError) as info:
        run_install(alpha, runtime)

    message = str(info.value)
    assert "osp is not resolvable on PATH" in message
    assert "--no-hooks" in message

    manifest = json.loads((alpha / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert manifest["hook_verify"]["ok"] is False
    assert manifest["hook_verify"]["command"] == "osp hook"
    assert (alpha / ".trae" / "hooks.json").is_file()


def test_verify_hook_decodes_utf8_output_under_cp936_locale(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    hook = tmp_path / "utf8_hook.py"
    hook.write_text(
        "import sys\n"
        "sys.stdin.buffer.read()\n"
        "sys.stdout.buffer.write('[OSP] ✔\\n'.encode('utf-8'))\n",
        encoding="utf-8",
    )
    if os.name == "nt":
        (bin_dir / "osp.cmd").write_text(
            f'@echo off\n"{sys.executable}" "{hook}" %*\n', encoding="utf-8"
        )
    else:
        shim = bin_dir / "osp"
        shim.write_text(
            f'#!/bin/sh\nexec "{sys.executable}" "{hook}" "$@"\n',
            encoding="utf-8",
        )
        shim.chmod(0o755)
    monkeypatch.setenv(
        "PATH", str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
    )
    monkeypatch.setattr(osp_install.subprocess, "_text_encoding", lambda: "cp936")
    target = tmp_path / "target"
    target.mkdir()

    result = osp_install.verify_hook(target)

    assert result["ok"] is True


def test_verify_hook_handles_none_stdout(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    target = tmp_path / "target"
    target.mkdir()
    completed = subprocess.CompletedProcess(
        args=osp_install.hook_command(),
        returncode=0,
        stdout=None,
        stderr="decode failed",
    )
    monkeypatch.setattr(
        osp_install.subprocess, "run", lambda *args, **kwargs: completed
    )

    result = osp_install.verify_hook(target)

    assert result["ok"] is False
    assert result["returncode"] == 0
    assert "decode failed" in result["message"]


def test_agent_plugin_installs_at_user_level(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()
    agent_home = tmp_path / "agent-home"

    result = run_install(
        alpha, runtime, agent_plugin=True, agent_home=agent_home
    )

    target = agent_home / "old-school-programming" / "0.2.0"
    assert target.is_dir()
    for manifest_name in (".trae-plugin", ".claude-plugin"):
        manifest = json.loads(
            (target / manifest_name / "plugin.json").read_text(encoding="utf-8")
        )
        assert manifest["version"] == "0.2.0"
    success = json.loads((target / ".success").read_text(encoding="utf-8"))
    assert success["version"] == "0.2.0"
    assert result["agent_plugin"]["path"] == str(target)

    stored = json.loads((alpha / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert stored["agent_plugin"] == {
        "agent": "trae",
        "version": "0.2.0",
        "path": str(target),
    }


def test_agent_plugin_home_failure_is_an_install_error(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    def fail_home(cls):
        raise RuntimeError("home unavailable")

    monkeypatch.delenv("USERPROFILE", raising=False)
    monkeypatch.setattr(Path, "home", classmethod(fail_home))

    with pytest.raises(osp_install.InstallError, match="resolve home directory"):
        run_install(alpha, runtime, agent_plugin=True)


def test_no_agent_plugin_skips_the_install(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    alpha = tmp_path / "alpha"
    alpha.mkdir()
    agent_home = tmp_path / "agent-home"

    result = run_install(alpha, tmp_path / "runtime", agent_home=agent_home)

    assert result["agent_plugin"] is False
    assert not (agent_home / "old-school-programming").exists()


def test_install_rejects_a_target_that_is_not_a_directory(tmp_path):
    target = tmp_path / "notes.txt"
    target.write_text("not a project\n", encoding="utf-8")

    with pytest.raises(osp_install.InstallError):
        run_install(target, tmp_path / "runtime")


def test_agent_flag_rejects_unknown_agents(tmp_path):
    target = tmp_path / "alpha"
    target.mkdir()

    assert osp_install.main(
        ["--target", str(target), "--runtime-dir", str(tmp_path / "r"), "--agent", "codex"]
    ) == 2
    assert osp_install.main(
        [
            "--target",
            str(target),
            "--runtime-dir",
            str(tmp_path / "r"),
            "--agent",
            "trae",
            "--no-venv",
            "--dry-run",
            "--json",
        ]
    ) == 0
