"""K75 — OSP_ROOT path contract tests (RED first)."""

import contextlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

from scripts import osp_init

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / "scripts" / "osp_hook.py"


def _state_project(tmp_path):
    project = tmp_path / "project"
    (project / ".osp").mkdir(parents=True)
    (project / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "OBSERVING"}), encoding="utf-8")
    (project / ".osp" / "state.md").write_text(
        "# OSP state\n\n| Current task | demo |\n| Last action | - |\n"
        "| Next step | - |\n| Steps | 0 |\n| Enforcement | OBSERVING |\n"
        "| Health | ok |\n",
        encoding="utf-8")
    return project


def _run_hook(payload, cwd):
    env = os.environ.copy()
    for key in ("TRAE_PROJECT_DIR", "CLAUDE_PROJECT_DIR"):
        env.pop(key, None)
    proc = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload), capture_output=True, text=True,
        encoding="utf-8", cwd=str(cwd), env=env,
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout.strip()


def test_session_start_injects_bundle_root_from_foreign_cwd(tmp_path):
    project = _state_project(tmp_path)
    out = _run_hook({"hook_event_name": "SessionStart", "cwd": str(project)},
                    tmp_path)
    ctx = json.loads(out)["hookSpecificOutput"]["additionalContext"]
    assert f"OSP_ROOT={REPO}" in ctx
    assert "scripts" in ctx and "templates" in ctx


def test_session_start_uninitialized_still_injects_osp_root(tmp_path):
    project = tmp_path / "empty"
    project.mkdir()
    out = _run_hook({"hook_event_name": "SessionStart", "cwd": str(project)},
                    tmp_path)
    ctx = json.loads(out)["hookSpecificOutput"]["additionalContext"]
    assert f"OSP_ROOT={REPO}" in ctx


def _tree(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    home = tmp_path / "home"
    skill = home / ".trae-cn" / "skills" / "demo" / "SKILL.md"
    skill.parent.mkdir(parents=True, exist_ok=True)
    skill.write_text(
        "---\nname: demo\ndescription: 'demo'\n---\n\n# demo\n",
        encoding="utf-8")
    appdata = tmp_path / "appdata"
    appdata.mkdir()
    return project, home, appdata


def _run_init(monkeypatch, project, home, appdata):
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(project))
    monkeypatch.setenv("APPDATA", str(appdata))
    monkeypatch.setattr(Path, "home", lambda: home)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = osp_init.main([])
    return stdout.getvalue(), code


def test_init_records_osp_root_when_manifest_is_missing(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    output, code = _run_init(monkeypatch, project, home, appdata)
    assert code == 0
    install = json.loads(
        (project / ".osp" / "install.json").read_text(encoding="utf-8"))
    assert install["osp_root"] == str(REPO)
    assert install.get("version")
    assert f"- OSP_ROOT: {REPO}" in output


def test_init_preserves_invalid_manifest_and_warns(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    install = project / ".osp" / "install.json"
    install.parent.mkdir()
    bad = str(tmp_path / "missing-root")
    install.write_text(json.dumps({"osp_root": bad}), encoding="utf-8")
    before = install.read_bytes()

    output, code = _run_init(monkeypatch, project, home, appdata)

    assert code == 0
    assert "does not exist" in output
    assert install.read_bytes() == before
