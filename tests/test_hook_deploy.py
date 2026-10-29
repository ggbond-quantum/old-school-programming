"""The deployed hooks.json command must run from a cwd that is not the project."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from scripts import osp_install

REPO = Path(__file__).resolve().parents[1]
QUOTED_HOOK = re.compile(r'"([^"]*osp_hook\.py)"')


def run_install(target, runtime):
    """Install one project with the test interpreter and no venv."""
    return osp_install.install(
        target=target,
        runtime_dir=runtime,
        python=str(sys.executable),
        host="trae",
        venv=False,
        hooks=True,
        plugin=True,
        repo=REPO,
    )


def test_deployed_hook_runs_from_a_different_cwd(tmp_path):
    runtime = tmp_path / "runtime"
    project = tmp_path / "alpha project"
    project.mkdir()

    run_install(project, runtime)

    # 1. the deployed SessionStart command is anchored to a quoted absolute path
    hooks = json.loads((project / ".trae" / "hooks.json").read_text(encoding="utf-8"))
    session = [
        hook["command"]
        for group in hooks["hooks"]["SessionStart"]
        for hook in group["hooks"]
        if "osp_hook.py" in hook.get("command", "")
    ]
    assert session, "no SessionStart hook command"
    command = session[0]
    match = QUOTED_HOOK.search(command)
    assert match, f"command is not anchored to a quoted path: {command!r}"
    script = match.group(1)
    assert Path(script).is_absolute(), script
    assert Path(script) == (project / "scripts" / "osp_hook.py").resolve()

    # 2. first state the hook should advance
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

    # 3. spawn the deployed script from a different cwd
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
        [sys.executable, script],
        input=json.dumps(payload).encode("utf-8"),
        cwd=str(tmp_path),
        capture_output=True,
        env=env,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")

    state = (osp / "state.md").read_text(encoding="utf-8")
    steps = [line for line in state.splitlines() if line.startswith("| Steps")]
    assert steps and steps[0].split("|")[2].strip() == "3", state

    ledger = (osp / "ledger.jsonl").read_text(encoding="utf-8")
    assert '"event": "PostToolUse"' in ledger
