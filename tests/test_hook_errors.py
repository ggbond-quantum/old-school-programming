"""A failing hook is recorded in .osp/hook-errors.log and still exits 0."""

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / "scripts" / "osp_hook.py"


def test_invalid_payload_is_logged_and_exits_zero(tmp_path):
    env = dict(os.environ)
    env["TRAE_PROJECT_DIR"] = str(tmp_path)
    proc = subprocess.run(
        [sys.executable, str(HOOK)],
        input=b"{not json",
        cwd=str(tmp_path),
        capture_output=True,
        env=env,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")

    log = tmp_path / ".osp" / "hook-errors.log"
    assert log.is_file(), "no hook-errors.log written"
    text = log.read_text(encoding="utf-8")
    assert "JSONDecodeError" in text


