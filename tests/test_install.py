"""Installer end-to-end (M5 C4): runtime, project copy, hooks merge, registry."""

import json
import sys
from pathlib import Path

import pytest

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]


def run_install(target, runtime, **options):
    """Install one project with the test interpreter and no venv."""
    return osp_install.install(
        target=target,
        runtime_dir=runtime,
        port=options.pop("port", None),
        python=str(sys.executable),
        host="trae",
        venv=False,
        hooks=options.pop("hooks", True),
        plugin=options.pop("plugin", True),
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


def test_installer_wires_two_projects_into_one_runtime(tmp_path):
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

    # 1. runtime copy + runtime.json
    for name in ("server", "roles", "templates", "scripts", "console"):
        assert (runtime / name).is_dir(), name
    assert (runtime / "console" / "dist" / "index.html").is_file()
    runtime_json = json.loads((runtime / "runtime.json").read_text(encoding="utf-8"))
    assert runtime_json == {
        "version": "0.1.0",
        "port": 6677,
        "python": str(sys.executable),
    }

    # 2. one registry entry per project
    from server.projects import ProjectRegistry

    entries = ProjectRegistry(runtime).list()
    assert [entry["id"] for entry in entries] == ["alpha", "beta"]
    assert first["project"]["id"] == "alpha"
    assert second["project"]["id"] == "beta"

    # 3. .osp/config.json and .osp/install.json
    config_a = json.loads((alpha / ".osp" / "config.json").read_text(encoding="utf-8"))
    assert config_a["project_id"] == "alpha"
    assert Path(config_a["runtime_dir"]) == runtime.resolve()

    manifest = json.loads((alpha / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert manifest["host"] == "trae"
    assert manifest["version"] == "0.1.0"
    assert Path(manifest["runtime_dir"]) == runtime.resolve()
    assert manifest["installed_at"]
    assert "scripts/osp_hook.py" in manifest["files"]
    assert "scripts/roleloader.mjs" in manifest["files"]
    assert any(path.startswith(".trae/skills/") for path in manifest["files"])
    assert ".trae/hooks.json" in manifest["files"]

    # 4. plugin copy, without the user-owned directories
    assert (alpha / ".trae" / "skills" / "osp-board" / "SKILL.md").is_file()
    assert (alpha / ".trae" / "rules" / "osp-core.md").is_file()
    assert (alpha / ".trae" / "skills" / "osp-build" / "SKILL.md").is_file()
    assert (alpha / ".trae" / "templates" / "spec.md").is_file()
    assert not (alpha / ".trae" / "documents").exists()
    assert not (alpha / ".trae" / "roles").exists()
    assert not (alpha / ".trae" / "scripts").exists()

    # 5. roles seed
    assert (alpha / "roles" / "engineer" / "role.toml").is_file()

    # 6. hooks merge: user entry kept, osp_hook.py anchored, original backed up
    merged = json.loads((alpha / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    merged_commands = hook_commands(merged)
    assert "echo user" in merged_commands
    assert osp_install.hook_command(alpha) in merged_commands
    assert not any(
        command == "python scripts/osp_hook.py" for command in merged_commands
    )
    backups = list((alpha / ".trae").glob("hooks.json.bak-*"))
    assert len(backups) == 1

    beta_hooks = json.loads((beta / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    beta_commands = hook_commands(beta_hooks)
    assert osp_install.hook_command(beta) in beta_commands
    assert "echo user" not in beta_commands

    # 7. marked .gitignore block
    gitignore = (alpha / ".gitignore").read_text(encoding="utf-8")
    assert gitignore.count(osp_install.GITIGNORE_START) == 1
    assert ".osp/roles.db" in gitignore
    assert ".osp/config.json" in gitignore


def test_install_without_the_plugin_wires_data_config_and_scripts_only(tmp_path):
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, runtime, plugin=False)

    # 1. the plugin is not copied and no hooks file or backup is written
    assert not (alpha / ".trae").exists()
    assert not (alpha / ".trae" / "hooks.json").exists()
    assert not list(alpha.glob(".trae/hooks.json.bak-*"))

    # 2. roles, thin scripts, and the project config are still wired
    assert (alpha / "roles" / "engineer" / "role.toml").is_file()
    assert (alpha / "scripts" / "osp_hook.py").is_file()
    assert (alpha / "scripts" / "roleloader.mjs").is_file()
    config = json.loads((alpha / ".osp" / "config.json").read_text(encoding="utf-8"))
    assert config["project_id"] == "alpha"
    assert Path(config["runtime_dir"]) == runtime.resolve()

    # 3. the manifest lists scripts only, never anything under .trae/
    manifest = json.loads((alpha / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert "scripts/osp_hook.py" in manifest["files"]
    assert "scripts/roleloader.mjs" in manifest["files"]
    assert not any(path.startswith(".trae/") for path in manifest["files"])


def test_second_install_keeps_files_and_does_not_duplicate_the_block(tmp_path):
    runtime = tmp_path / "alpha-runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, runtime)
    result = run_install(alpha, runtime)

    assert "scripts/osp_hook.py" in result["kept"]
    assert ".trae/skills/osp-board/SKILL.md" in result["kept"]
    assert (alpha / ".gitignore").read_text(encoding="utf-8").count(
        osp_install.GITIGNORE_START
    ) == 1

    from server.projects import ProjectRegistry

    assert len(ProjectRegistry(runtime).list()) == 1


def test_force_overwrites_a_local_edit(tmp_path):
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    run_install(alpha, runtime)
    hook = alpha / "scripts" / "osp_hook.py"
    hook.write_text("local edit\n", encoding="utf-8")

    run_install(alpha, runtime)
    assert hook.read_text(encoding="utf-8") == "local edit\n"

    run_install(alpha, runtime, force=True)
    assert hook.read_text(encoding="utf-8") != "local edit\n"


def test_dry_run_reports_actions_without_writing(tmp_path):
    runtime = tmp_path / "runtime"
    alpha = tmp_path / "alpha"
    alpha.mkdir()

    result = run_install(alpha, runtime, dry_run=True)

    assert result["actions"]
    assert not runtime.exists()
    assert not (alpha / ".trae").exists()
    assert not (alpha / ".osp").exists()
    assert not (alpha / ".gitignore").exists()
    assert not (alpha / "roles").exists()


def test_uninstall_removes_installed_files_and_keeps_project_data(tmp_path):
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
    assert not (alpha / "scripts" / "osp_hook.py").exists()
    assert not (alpha / "scripts" / "roleloader.mjs").exists()
    assert not (alpha / ".trae" / "hooks.json").exists()
    assert not (alpha / ".trae" / "skills" / "osp-board" / "SKILL.md").exists()
    assert not (alpha / ".osp" / "config.json").exists()
    assert (alpha / "roles" / "engineer" / "role.toml").is_file()
    assert (docs / "keep.md").is_file()
    assert board.is_file()

    from server.projects import ProjectRegistry

    assert ProjectRegistry(runtime).list() == []


def test_install_replaces_a_stale_osp_command_and_keeps_user_hooks(tmp_path):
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
    assert osp_install.hook_command(alpha) in commands
    assert len([c for c in commands if "osp_hook.py" in c]) == 1
    backups = list((alpha / ".trae").glob("hooks.json.bak-*"))
    assert len(backups) == 1


def test_install_rejects_a_target_that_is_not_a_directory(tmp_path):
    target = tmp_path / "notes.txt"
    target.write_text("not a project\n", encoding="utf-8")

    with pytest.raises(osp_install.InstallError):
        run_install(target, tmp_path / "runtime")


def test_host_flag_rejects_unimplemented_hosts(tmp_path):
    target = tmp_path / "alpha"
    target.mkdir()

    assert osp_install.main(
        ["--target", str(target), "--runtime-dir", str(tmp_path / "r"), "--host", "codex"]
    ) == 2
    assert osp_install.main(
        [
            "--target",
            str(target),
            "--runtime-dir",
            str(tmp_path / "r"),
            "--host",
            "trae",
            "--no-venv",
            "--dry-run",
            "--json",
        ]
    ) == 0
