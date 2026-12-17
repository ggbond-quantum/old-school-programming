"""A failing hook is recorded and exits 0; the runtime dispatches every event."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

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


def test_handle_dispatches_session_start(tmp_path):
    from scripts import osp_hook as hooks

    out = hooks.handle({"hook_event_name": "SessionStart", "cwd": str(tmp_path)})

    context = out["hookSpecificOutput"]["additionalContext"]
    assert context.startswith("[OSP]")
    assert "not initialized" in context


def test_handle_dispatches_pre_tool_use_deny(tmp_path):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps(
            {"mode": "ARMED", "files_scope": [str(tmp_path / "allowed")], "hash": "allow"}
        ),
        encoding="utf-8",
    )
    out = hooks.handle(
        {
            "hook_event_name": "PreToolUse",
            "cwd": str(tmp_path),
            "tool_name": "Write",
            "tool_input": {"file_path": str(tmp_path / "outside.txt")},
        }
    )

    decision = out["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    assert "OSP_OUT_OF_SCOPE" in decision["permissionDecisionReason"]


@pytest.mark.parametrize(
    ("relative_scope", "relative_file"),
    ((True, False), (False, True)),
)
def test_armed_scope_resolves_paths_against_project_root(
    tmp_path, relative_scope, relative_file
):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    scope = "allowed" if relative_scope else str(tmp_path / "allowed")
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "ARMED", "files_scope": [scope], "hash": "allow"}),
        encoding="utf-8",
    )
    file_path = (
        "allowed/note.txt" if relative_file else str(tmp_path / "allowed" / "note.txt")
    )

    out = hooks.on_pre_tool_use(
        str(tmp_path),
        {"tool_name": "Write", "tool_input": {"file_path": file_path}},
    )

    assert out == {}


@pytest.mark.parametrize(
    "state_path",
    (".osp/kanban.md", ".osp/roles/engineer/worklog.jsonl"),
)
@pytest.mark.parametrize(
    "tool",
    ("Write", "Edit", "MultiEdit", "NotebookEdit",
     "Replace", "Apply", "Save", "apply_patch"),
)
def test_hand_edit_of_machine_state_is_denied_in_armed(tmp_path, state_path, tool):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "ARMED", "hash": "allow"}), encoding="utf-8"
    )
    out = hooks.on_pre_tool_use(
        str(tmp_path),
        {"tool_name": tool, "tool_input": {"file_path": state_path}},
    )

    decision = out["hookSpecificOutput"]
    assert decision["permissionDecision"] == "deny"
    assert "OSP_STATE_HAND_EDIT" in decision["permissionDecisionReason"]
    assert "osp_events.py" in decision["permissionDecisionReason"]


def test_hand_edit_is_recorded_but_not_blocked_in_observing(tmp_path):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "OBSERVING"}), encoding="utf-8"
    )
    out = hooks.on_pre_tool_use(
        str(tmp_path),
        {"tool_name": "Edit",
         "tool_input": {"file_path": ".osp/roles/am/worklog.jsonl"}},
    )

    assert out == {}
    lines = (tmp_path / ".osp" / "ledger.jsonl").read_text(
        encoding="utf-8").splitlines()
    record = json.loads(lines[-1])
    assert record["would_block"] is True
    assert record["reason"] == "OSP_STATE_HAND_EDIT"
    assert record["mode"] == "OBSERVING"


@pytest.mark.parametrize(
    ("tool", "path"),
    (("Read", ".osp/kanban.md"),
     ("Write", "docs/notes.md"),
     ("Write", ".osp/roles/am/notes.md"),
     ("Write", ".osp/roles/am/deep/worklog.jsonl")),
)
def test_hand_edit_ban_ignores_reads_and_unrelated_paths(tmp_path, tool, path):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "ARMED", "hash": "allow"}), encoding="utf-8"
    )
    out = hooks.on_pre_tool_use(
        str(tmp_path),
        {"tool_name": tool, "tool_input": {"file_path": path}},
    )

    assert out == {}


def test_handle_dispatches_post_tool_use(tmp_path):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "OBSERVING"}), encoding="utf-8"
    )
    out = hooks.handle(
        {
            "hook_event_name": "PostToolUse",
            "cwd": str(tmp_path),
            "tool_name": "Write",
            "tool_input": {"file_path": str(tmp_path / "note.txt")},
        }
    )

    assert out == {}
    assert (tmp_path / ".osp" / "state.md").is_file()
    lines = (tmp_path / ".osp" / "ledger.jsonl").read_text(
        encoding="utf-8").splitlines()
    records = [json.loads(line) for line in lines if line.strip()]
    assert any(record["event"] == "PostToolUse" for record in records)


def test_handle_dispatches_stop_block(tmp_path):
    from scripts import osp_hook as hooks

    (tmp_path / ".osp").mkdir()
    (tmp_path / ".osp" / "contract.json").write_text(
        json.dumps({"mode": "ARMED"}), encoding="utf-8"
    )
    (tmp_path / ".osp" / "plan.md").write_text(
        "- [ ] unfinished criterion\n", encoding="utf-8"
    )

    out = hooks.handle({"hook_event_name": "Stop", "cwd": str(tmp_path)})

    assert out["decision"] == "block"
    assert "OSP_EVIDENCE_GATE" in out["reason"]


@pytest.mark.parametrize("event", ("UserPromptSubmit", "Notification", "Unknown"))
def test_handle_ignores_unhandled_events(tmp_path, event):
    from scripts import osp_hook as hooks

    assert hooks.handle({"hook_event_name": event, "cwd": str(tmp_path)}) == {}
