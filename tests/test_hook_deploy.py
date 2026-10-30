"""The runtime hook command must run from a cwd that is not the project."""

import json
import os
import subprocess
import sys
from pathlib import Path

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]


def fake_osp(tmp_path, monkeypatch) -> None:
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


def run_install(target, runtime):
    """Install one project with the test interpreter and no venv."""
    return osp_install.install(
        target=target,
        runtime_dir=runtime,
        python=str(sys.executable),
        agent="trae",
        agent_plugin=False,
        venv=False,
        hooks=True,
        repo=REPO,
    )


def seed_state(project: Path) -> Path:
    """Give the hook a contract and a three-line state to advance."""
    osp = project / ".osp"
    osp.mkdir(exist_ok=True)
    (osp / "contract.json").write_text(
        json.dumps({"mode": "OBSERVING"}), encoding="utf-8"
    )
    (osp / "state.md").write_text(
        "# OSP state (machine-maintained; do not edit by hand)\n\n"
        "| Current task | deploy test |\n"
        "| Last action | - |\n"
        "| Next step | (pending) |\n"
        "| Steps | 2 |\n",
        encoding="utf-8",
    )
    return osp


def assert_state_advanced(sp: Path) -> None:
    state = (sp / "state.md").read_text(encoding="utf-8")
    steps = [line for line in state.splitlines() if line.startswith("| Steps")]
    assert steps and steps[0].split("|")[2].strip() == "3", state
    ledger = (sp / "ledger.jsonl").read_text(encoding="utf-8")
    assert '"event": "PostToolUse"' in ledger


def test_the_shim_still_runs_from_a_different_cwd(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    sp = seed_state(project)

    env = dict(os.environ)
    env["TRAE_PROJECT_DIR"] = str(project)
    payload = {
        "hook_event_name": "PostToolUse",
        "session_id": "shim-test",
        "tool_name": "Write",
        "tool_input": {"file_path": str(project / "note.txt")},
        "cwd": str(tmp_path),
    }
    proc = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "osp_hook.py")],
        input=json.dumps(payload).encode("utf-8"),
        cwd=str(tmp_path),
        capture_output=True,
        env=env,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")

    assert_state_advanced(sp)


def test_deployed_hook_command_runs_from_a_different_cwd(tmp_path, monkeypatch):
    fake_osp(tmp_path, monkeypatch)
    runtime = tmp_path / "runtime"
    project = tmp_path / "alpha project"
    project.mkdir()

    run_install(project, runtime)

    # 1. the deployed command is the literal runtime verb
    hooks = json.loads((project / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    session = [
        hook["command"]
        for group in hooks["hooks"]["SessionStart"]
        for hook in group["hooks"]
    ]
    assert session == ["osp hook"]

    # 2. spawn the literal command from a different cwd
    sp = seed_state(project)
    env = dict(os.environ)
    env["TRAE_PROJECT_DIR"] = str(project)
    payload = {
        "hook_event_name": "PostToolUse",
        "session_id": "deploy-test",
        "tool_name": "Write",
        "tool_input": {"file_path": str(project / "note.txt")},
        "cwd": str(tmp_path),
    }
    proc = subprocess.run(
        "osp hook",
        shell=True,
        input=json.dumps(payload).encode("utf-8"),
        cwd=str(tmp_path),
        capture_output=True,
        env=env,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")

    assert_state_advanced(sp)
