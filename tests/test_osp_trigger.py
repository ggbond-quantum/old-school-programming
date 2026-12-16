"""Trigger intake: fast-path routing, threads, duplicate suppression, ack."""

import json
from pathlib import Path

from scripts import osp_board, osp_hook, osp_trigger

REPO = Path(__file__).resolve().parents[1]


def _project(tmp_path):
    root = str(tmp_path)
    row, error = osp_board.add(root, "demo item", "docs/specs/x.md", "feature")
    assert error is None
    _, error = osp_board.move(root, row["id"], "doing")
    assert error is None
    return root, row["id"]


def test_ingest_routes_worker_item_and_counts_pending(tmp_path):
    root, item = _project(tmp_path)
    record, error = osp_trigger.ingest(
        root, "ci", "ci/log", "pr:o/r#1", item, "failure", "pytest failed",
        payload="ci/1",
    )
    assert error is None
    assert record["route"] == "worker"
    assert record["reason"] == "item-doing"
    assert record["thread"] == "pr:o/r#1"
    assert osp_trigger.pending_count(root) == 1


def test_human_required_routes_ticket(tmp_path):
    root, item = _project(tmp_path)
    record, error = osp_trigger.ingest(
        root, "im", "im:ops", "", item, "question", "can we ship?",
        human_required=True,
    )
    assert error is None
    assert record["route"] == "ticket"
    assert record["reason"] == "human-required"


def test_missing_item_routes_am(tmp_path):
    root, _ = _project(tmp_path)
    record, error = osp_trigger.ingest(
        root, "github", "gh/pr", "", "", "comment", "review comment")
    assert error is None
    assert record["route"] == "am"
    assert record["reason"] == "no-item"


def test_item_not_doing_routes_am(tmp_path):
    root, _ = _project(tmp_path)
    other, error = osp_board.add(root, "backlog item", "docs/specs/y.md", "feature")
    assert error is None
    record, error = osp_trigger.ingest(
        root, "ci", "ci/log", "", other["id"], "failure", "flaky")
    assert error is None
    assert record["route"] == "am"
    assert record["reason"] == "item-not-doing"


def test_duplicate_external_id_is_idempotent(tmp_path):
    root, item = _project(tmp_path)
    first, error = osp_trigger.ingest(
        root, "ci", "ci/log", "", item, "failure", "x", external_id="run-1")
    assert error is None
    second, error = osp_trigger.ingest(
        root, "ci", "ci/log", "", item, "failure", "x", external_id="run-1")
    assert error is None
    assert second["duplicate"] is True
    assert second["id"] == first["id"]
    assert len(osp_trigger.thread_events(root, item)) == 1


def test_ack_removes_pending_and_thread_keeps_history(tmp_path):
    root, item = _project(tmp_path)
    record, error = osp_trigger.ingest(
        root, "im", "im:ops", item, item, "instruction", "also update docs")
    assert error is None
    assert osp_trigger.pending_count(root) == 1
    ack, error = osp_trigger.ack(root, record["id"], ticket="D1")
    assert error is None
    assert ack["status"] == "acked"
    assert osp_trigger.pending_count(root) == 0
    assert osp_trigger.list_triggers(root, status="all")[0]["status"] == "acked"
    assert len(osp_trigger.thread_events(root, item)) == 1


def test_unknown_source_or_kind_refused(tmp_path):
    root, _ = _project(tmp_path)
    _, error = osp_trigger.ingest(root, "pager", "", "", "", "failure", "x")
    assert error.startswith("REFUSED:")
    _, error = osp_trigger.ingest(root, "ci", "", "", "", "rumor", "x")
    assert error.startswith("REFUSED:")


def test_cli_ingest_count_and_thread(tmp_path, capsys):
    root, item = _project(tmp_path)
    assert osp_trigger.main([
        "--root", root, "ingest", "--source", "cron", "--kind", "reminder",
        "--summary", "daily check", "--thread", "cron:daily", "--json",
    ]) == 0
    record = json.loads(capsys.readouterr().out.strip())
    assert record["route"] == "am"

    assert osp_trigger.main(["--root", root, "count"]) == 0
    assert capsys.readouterr().out.strip() == "1"

    assert osp_trigger.main([
        "--root", root, "thread", "--thread", "cron:daily", "--json",
    ]) == 0
    events = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert events[0]["summary"] == "daily check"


def test_session_start_reports_pending_triggers(tmp_path):
    root, item = _project(tmp_path)
    osp_dir = Path(root) / ".osp"
    (osp_dir / "contract.json").write_text(
        '{"mode": "OBSERVING"}', encoding="utf-8")
    (osp_dir / "state.md").write_text(
        "| Current task | demo |\n| Last action | - |\n"
        "| Next step | - |\n| Steps | 1 |\n",
        encoding="utf-8",
    )
    _, error = osp_trigger.ingest(root, "ci", "ci/log", "", item, "failure", "x")
    assert error is None
    context = osp_hook.on_session_start(root, {})["hookSpecificOutput"]["additionalContext"]
    assert "triggers 1" in context


def test_protocol_dispatch_and_watchdog_name_the_seams():
    dispatch_contract = (REPO / "skills/osp-workflow/dispatch.md").read_text(encoding="utf-8")
    for token in (
        "## Triggers, threads, and channels",
        "thread",
        "channel",
        "kind=instruction",
        "osp_trigger.py",
    ):
        assert token in dispatch_contract, token

    dispatch = (REPO / "skills/osp-triage/references/osp-dispatch.md").read_text(encoding="utf-8")
    assert "osp_trigger.py list --item" in dispatch
    assert "kind instruction" in dispatch

    watchdog = (REPO / "skills/osp-watchdog/references/osp-watchdog.md").read_text(encoding="utf-8")
    assert "## External runner contract" in watchdog
    assert "check --json --strict" in watchdog


