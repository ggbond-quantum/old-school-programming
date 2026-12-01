"""osp umbrella CLI (M6 C5): help, native verbs, delegation, JSON calls."""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_cli():
    """Load cli/osp.py as a module without requiring a cli package."""
    path = ROOT / "cli" / "osp.py"
    spec = importlib.util.spec_from_file_location("osp_cli", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def osp():
    return load_cli()


@pytest.mark.parametrize("argv", (["--help"], ["help"], ["-h"]))
def test_help_lists_the_verbs(osp, capsys, argv):
    assert osp.main(argv) == 0
    output = capsys.readouterr().out
    for verb in (
        "install",
        "version",
        "hook",
        "serve",
        "status",
        "stop",
        "projects",
        "uninstall",
        "roles",
        "board",
        "request",
        "log",
        "init",
        "graph",
        "eval",
        "bootstrap",
    ):
        assert verb in output


def test_version_prints_the_shipped_version_without_server_contact(
    osp, monkeypatch, capsys
):
    def fail_network(*args, **kwargs):
        raise AssertionError("osp version must not contact the role server")

    monkeypatch.setattr(osp, "http_json", fail_network)
    monkeypatch.setattr(osp.urllib.request, "urlopen", fail_network)

    assert osp.main(["version"]) == 0

    captured = capsys.readouterr()
    assert captured.out == "OSP 0.2.1\n"
    assert captured.err == ""


def test_version_flag_is_not_an_alias(osp, capsys):
    assert osp.main(["--version"]) == 1

    captured = capsys.readouterr()
    assert captured.out != "OSP 0.2.1\n"
    assert captured.err == "unknown command: --version\n"


@pytest.mark.parametrize("agent_args", ([], ["--agent", "trae"]))
def test_install_delegates_to_wire_project(
    osp, monkeypatch, capsys, tmp_path, agent_args
):
    calls = {}

    def fake_wire_project(install, target, python=None, **kwargs):
        calls["install"] = install
        calls["target"] = target
        calls["python"] = python
        calls.update(kwargs)
        return {"project": {"id": "my-app", "root": str(Path(target).resolve())}}

    monkeypatch.setattr(osp.osp_setup, "wire_project", fake_wire_project)

    target = tmp_path / "my-app"
    assert osp.main(["install", str(target), *agent_args]) == 0

    assert Path(calls["install"]) == osp.INSTALL_ROOT
    assert Path(calls["target"]).resolve() == target.resolve()
    assert calls["agent"] == "trae"
    assert calls["agent_plugin"] is True
    assert calls["hooks"] is True
    assert calls["dry_run"] is False
    assert "project my-app ->" in capsys.readouterr().out


def test_install_rejects_an_unknown_agent_and_lists_available(osp, capsys, tmp_path):
    assert osp.main(["install", str(tmp_path / "app"), "--agent", "codex"]) == 2

    err = capsys.readouterr().err
    assert "available: trae" in err


def test_install_forwards_plugin_and_hook_flags(osp, monkeypatch, tmp_path):
    seen = {}

    def fake_wire_project(install, target, python=None, **kwargs):
        seen.update(kwargs)
        return {"project": {"id": "app", "root": str(target)}}

    monkeypatch.setattr(osp.osp_setup, "wire_project", fake_wire_project)

    assert osp.main(
        [
            "install",
            str(tmp_path / "app"),
            "--no-agent-plugin",
            "--no-hooks",
            "--agent-home",
            str(tmp_path / "agent-home"),
        ]
    ) == 0

    assert seen["agent_plugin"] is False
    assert seen["hooks"] is False
    assert seen["agent_home"] == str(tmp_path / "agent-home")


def test_install_dry_run_name_does_not_write_registry(osp, monkeypatch, tmp_path):
    from server import config

    runtime = tmp_path / "runtime"
    runtime.mkdir()
    registry = {
        "version": 1,
        "projects": [{"id": "app", "name": "app", "root": str(tmp_path / "app")}],
    }
    (runtime / "projects.json").write_text(json.dumps(registry), encoding="utf-8")
    writes = []

    def fake_wire_project(install, target, python=None, **kwargs):
        assert kwargs["dry_run"] is True
        return {"project": dict(registry["projects"][0]), "dry_run": True}

    monkeypatch.setattr(osp, "INSTALL_ROOT", runtime)
    monkeypatch.setattr(osp.osp_setup, "wire_project", fake_wire_project)
    monkeypatch.setattr(
        config,
        "save_registry",
        lambda install, data: writes.append((install, data)),
    )

    assert osp.main(
        ["install", str(tmp_path / "app"), "--dry-run", "--name", "renamed"]
    ) == 0

    assert writes == []


def test_hook_verb_runs_the_runtime_dispatcher(osp, monkeypatch):
    from server import hooks

    monkeypatch.setattr(hooks, "main", lambda: 0)

    assert osp.main(["hook"]) == 0


def test_roles_maps_to_list_and_forwards_to_node(osp, monkeypatch):
    seen = {}

    def fake_run(args, **kwargs):
        seen["args"] = args
        seen["env"] = kwargs.get("env")
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(osp.subprocess, "run", fake_run)

    assert osp.main(["roles", "sync", "--json"]) == 0

    assert seen["args"][2:] == ["list", "sync", "--json"]
    assert Path(seen["args"][0]) == osp.INSTALL_ROOT / "bin" / "node.exe"
    assert Path(seen["args"][1]) == osp.INSTALL_ROOT / "scripts" / "roleloader.mjs"
    assert seen["env"]["OSP_RUNTIME_DIR"] == str(osp.INSTALL_ROOT)


def test_delegated_verb_returns_the_child_exit_code(osp, monkeypatch):
    monkeypatch.setattr(
        osp.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 3),
    )
    assert osp.main(["board", "--json"]) == 3


@pytest.mark.parametrize("verb", ("init", "graph", "eval", "bootstrap"))
def test_analysis_verbs_delegate_to_the_bundled_script(osp, monkeypatch, verb):
    seen = {}

    def fake_run(args, **kwargs):
        seen["args"] = args
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(osp.subprocess, "run", fake_run)

    assert osp.main([verb, "--flag"]) == 0

    assert seen["args"][0] == osp.sys.executable
    assert Path(seen["args"][1]) == osp.INSTALL_ROOT / "scripts" / f"osp_{verb}.py"
    assert seen["args"][2:] == ["--flag"]


def test_analysis_verb_returns_the_child_exit_code(osp, monkeypatch):
    monkeypatch.setattr(
        osp.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 4),
    )

    assert osp.main(["graph"]) == 4


def test_http_json_parses_the_body(osp, monkeypatch, tmp_path):
    monkeypatch.setattr(osp, "INSTALL_ROOT", tmp_path)
    (tmp_path / "runtime.json").write_text(
        json.dumps({"version": "1.0.0", "port": 6123, "python": "python"}),
        encoding="utf-8",
    )
    seen = {}

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b'{"status": "ok", "db": "roles.db"}'

    def fake_urlopen(request, timeout=None):
        seen["url"] = request.full_url
        seen["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(osp.urllib.request, "urlopen", fake_urlopen)

    body = osp.http_json("/api/health")

    assert body == {"status": "ok", "db": "roles.db"}
    assert seen["url"] == "http://127.0.0.1:6123/api/health"
    assert seen["timeout"] == 5


def test_noninteractive_uninstall_requires_yes(osp, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(osp.sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda prompt: "yes")
    monkeypatch.setattr(osp, "cmd_stop", lambda argv: calls.append("stop") or 0)
    monkeypatch.setattr(
        osp.osp_setup,
        "uninstall",
        lambda install, defer_tree=True: calls.append("uninstall") or {
            "install": install,
            "removed": False,
            "path_removed": True,
            "cleanup": None,
        },
    )

    assert osp.main(["uninstall"]) == 1

    assert calls == []
    assert "--yes" in capsys.readouterr().err


def test_interactive_uninstall_accepts_confirmation(osp, monkeypatch):
    monkeypatch.setattr(osp.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt: "yes")
    monkeypatch.setattr(osp, "cmd_stop", lambda argv: 0)
    monkeypatch.setattr(
        osp.osp_setup,
        "uninstall",
        lambda install, defer_tree=True: {
            "install": install,
            "removed": False,
            "path_removed": True,
            "cleanup": None,
        },
    )

    assert osp.main(["uninstall"]) == 0


def test_uninstall_spawns_the_cleanup_script_without_a_shell(osp, monkeypatch, capsys):
    calls = {}
    cleanup = r"C:\Temp\osp-cleanup-1.cmd"

    monkeypatch.setattr(osp, "cmd_stop", lambda argv: 0)
    monkeypatch.setattr(
        osp.osp_setup,
        "uninstall",
        lambda install, defer_tree=True: {
            "install": install,
            "removed": False,
            "path_removed": True,
            "cleanup": cleanup,
        },
    )

    def fake_popen(args, **kwargs):
        calls["args"] = args
        calls["kwargs"] = kwargs

        class Child:
            pid = 1

        return Child()

    monkeypatch.setattr(osp.subprocess, "Popen", fake_popen)

    assert osp.main(["uninstall", "--yes"]) == 0

    assert calls["args"] == ["cmd", "/c", cleanup]
    assert calls["kwargs"].get("shell") in (None, False)
    assert calls["kwargs"]["close_fds"] is True
    assert "cleanup scheduled for" in capsys.readouterr().out


def test_uninstall_stops_and_waits_for_server_before_cleanup(
    osp, monkeypatch, tmp_path
):
    monkeypatch.setattr(osp, "INSTALL_ROOT", tmp_path)
    events = []

    def fake_http_json(path, method="GET", port=None):
        events.append("stop")
        return {}

    def fake_wait_for_down(port):
        events.append("wait")
        return True

    def fake_uninstall(install, defer_tree=True):
        events.append("uninstall")
        return {
            "install": install,
            "removed": False,
            "path_removed": True,
            "cleanup": None,
        }

    monkeypatch.setattr(osp, "http_json", fake_http_json)
    monkeypatch.setattr(osp, "_wait_for_down", fake_wait_for_down)
    monkeypatch.setattr(osp.osp_setup, "uninstall", fake_uninstall)

    assert osp.main(["uninstall", "--yes"]) == 0

    assert events == ["stop", "wait", "uninstall"]


def test_uninstall_aborts_when_the_server_does_not_stop(
    osp, monkeypatch, capsys
):
    calls = []
    monkeypatch.setattr(osp, "cmd_stop", lambda argv: 1)

    def fake_uninstall(install, defer_tree=True):
        calls.append(install)
        return {
            "install": install,
            "removed": False,
            "path_removed": False,
            "cleanup": None,
        }

    monkeypatch.setattr(osp.osp_setup, "uninstall", fake_uninstall)

    assert osp.main(["uninstall", "--yes"]) == 1

    assert calls == []
    assert "role server did not stop" in capsys.readouterr().err


def test_uninstall_reports_a_cleanup_start_failure(osp, monkeypatch, capsys):
    monkeypatch.setattr(osp, "cmd_stop", lambda argv: 0)
    monkeypatch.setattr(
        osp.osp_setup,
        "uninstall",
        lambda install, defer_tree=True: {
            "install": install,
            "removed": False,
            "path_removed": True,
            "cleanup": r"C:\Temp\osp-cleanup-1.cmd",
        },
    )

    def fail_popen(args, **kwargs):
        raise OSError("cleanup unavailable")

    monkeypatch.setattr(osp.subprocess, "Popen", fail_popen)

    assert osp.main(["uninstall", "--yes"]) == 1

    captured = capsys.readouterr()
    assert "cleanup failed: cleanup unavailable" in captured.err
    assert "cleanup scheduled" not in captured.out


def test_unknown_verb_prints_usage(osp, capsys):
    assert osp.main(["nope"]) == 1
    assert "install" in capsys.readouterr().out


def test_serve_data_registers_the_directory_and_sets_the_default(osp, monkeypatch, tmp_path):
    install = tmp_path / "install"
    install.mkdir()
    data = tmp_path / "project"
    data.mkdir()
    venv_python = install / "python.exe"
    venv_python.write_text("", encoding="utf-8")
    seen = {}

    monkeypatch.setattr(osp, "INSTALL_ROOT", install)
    monkeypatch.setattr(osp, "_register_data", lambda path: "data-proj")
    monkeypatch.setattr(osp, "_healthy", lambda port: False)
    monkeypatch.setattr(osp, "_wait_for_health", lambda port, timeout=45.0: True)
    monkeypatch.setattr(osp.osp_setup, "venv_python", lambda root: venv_python)

    class FakeProcess:
        pid = 1234

    def fake_popen(args, **kwargs):
        seen["args"] = args
        seen["env"] = kwargs.get("env")
        return FakeProcess()

    monkeypatch.setattr(osp.subprocess, "Popen", fake_popen)

    assert osp.main(["serve", "--data", str(data), "--port", "6688"]) == 0
    assert seen["args"] == [str(venv_python), "-m", "server"]
    assert seen["env"]["OSP_RUNTIME_DIR"] == str(install)
    assert seen["env"]["OSP_PROJECT"] == "data-proj"
    assert seen["env"]["OSP_ROLE_PORT"] == "6688"


def test_serve_data_rejects_a_missing_directory(osp, capsys, tmp_path):
    missing = tmp_path / "missing"

    assert osp.main(["serve", "--data", str(missing)]) == 1
    assert "does not exist" in capsys.readouterr().err


def test_help_lists_the_serve_foreground_flag(osp, capsys):
    assert osp.main(["help"]) == 0

    assert "--foreground" in capsys.readouterr().out


def test_serve_foreground_runs_the_server_in_this_terminal(
    osp, monkeypatch, tmp_path, capsys
):
    install = tmp_path / "install"
    install.mkdir()
    data = tmp_path / "project"
    data.mkdir()
    venv_python = install / "python.exe"
    venv_python.write_text("", encoding="utf-8")
    seen = {}

    monkeypatch.setattr(osp, "INSTALL_ROOT", install)
    monkeypatch.setattr(osp, "_register_data", lambda path: "data-proj")
    monkeypatch.setattr(osp, "_healthy", lambda port: False)
    monkeypatch.setattr(osp.osp_setup, "venv_python", lambda root: venv_python)

    def fake_run(args, **kwargs):
        seen["args"] = args
        seen["kwargs"] = kwargs
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(osp.subprocess, "run", fake_run)

    assert (
        osp.main(
            ["serve", "--foreground", "--data", str(data), "--port", "6688"]
        )
        == 0
    )

    assert seen["args"] == [str(venv_python), "-m", "server"]
    assert Path(seen["kwargs"]["cwd"]) == install
    assert seen["kwargs"]["stdin"] == subprocess.DEVNULL
    assert seen["kwargs"]["close_fds"] is True
    assert "creationflags" not in seen["kwargs"]
    assert seen["kwargs"]["env"]["OSP_RUNTIME_DIR"] == str(install)
    assert seen["kwargs"]["env"]["OSP_PROJECT"] == "data-proj"
    assert seen["kwargs"]["env"]["OSP_ROLE_PORT"] == "6688"
    out = capsys.readouterr().out
    assert "foreground" in out
    assert "osp stop" in out


def test_serve_foreground_treats_ctrl_c_as_a_clean_exit(
    osp, monkeypatch, tmp_path
):
    install = tmp_path / "install"
    install.mkdir()
    venv_python = install / "python.exe"
    venv_python.write_text("", encoding="utf-8")
    monkeypatch.setattr(osp, "INSTALL_ROOT", install)
    monkeypatch.setattr(osp, "_healthy", lambda port: False)
    monkeypatch.setattr(osp.osp_setup, "venv_python", lambda root: venv_python)

    def fake_run(args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(osp.subprocess, "run", fake_run)

    assert osp.main(["serve", "--foreground"]) == 0
