"""State.md contract: the hook preserves enforcement and health rows."""

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / "scripts" / "osp_hook.py"


def test_update_state_keeps_enforcement_and_health(tmp_path):
    osp = tmp_path / ".osp"
    osp.mkdir()
    (osp / "contract.json").write_text(
        json.dumps({"mode": "OBSERVING"}), encoding="utf-8")
    (osp / "state.md").write_text(
        "# OSP state\n\n"
        "| Current task | K1 |\n"
        "| Last action | - |\n"
        "| Next step | (pending) |\n"
        "| Steps | 3 |\n",
        encoding="utf-8",
    )

    payload = {
        "hook_event_name": "PostToolUse",
        "tool_name": "Edit",
        "tool_input": {"file_path": str(tmp_path / "a.md")},
        "cwd": str(tmp_path),
    }
    env = os.environ.copy()
    for key in ("TRAE_PROJECT_DIR", "CLAUDE_PROJECT_DIR"):
        env.pop(key, None)
    proc = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload), capture_output=True, text=True,
        encoding="utf-8", cwd=str(tmp_path), env=env,
    )
    assert proc.returncode == 0, proc.stderr

    text = (osp / "state.md").read_text(encoding="utf-8")
    assert "| Enforcement | OBSERVING |" in text
    assert "| Health | (pending) |" in text
    assert "| Steps | 4 |" in text
