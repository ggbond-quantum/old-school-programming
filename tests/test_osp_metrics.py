"""Weekly review and failure-recording tests for scripts/osp_metrics.py."""

import json

from scripts import osp_attention, osp_board, osp_docs_index, osp_metrics

NOW = "2026-12-03T12:00:00+08:00"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def ticket(ticket_id, item, ticket_type, status="open"):
    return {
        "ts": "2026-12-03T10:00:00+08:00", "event": "opened", "id": ticket_id,
        "item": item, "type": ticket_type, "human_required": True,
        "reversibility": "two-way", "question": "Question?", "options": [],
        "recommendation": "answer", "evidence": [], "blast_radius": "none",
        "deadline": None, "default_action": "block", "requester": "am",
        "channel": "am_chat", "status": status,
    }


def make_root(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    osp_board.save(root, [
        {"id": "K1", "task": "Done", "type": "feature", "status": "done",
         "primary_doc": "docs/specs/note.md", "updated": "2026-12-02T11:00:00",
         "note": "", "parent": ""},
        {"id": "K2", "task": "Stale", "type": "bug", "status": "doing",
         "primary_doc": "docs/specs/note.md", "updated": "2026-11-20T10:00:00",
         "note": "", "parent": ""},
        {"id": "K3", "task": "Algorithm", "type": "algorithm",
         "status": "done", "primary_doc": "docs/specs/note.md",
         "updated": "2026-12-02T11:00:00", "note": "", "parent": ""},
    ])
    write(root / ".osp" / "inbox.jsonl",
          "\n".join(json.dumps(event) for event in (
              ticket("D1", "K1", "product"),
              ticket("D2", "K3", "acceptance"),
              ticket("D3", "K1", "merge", status="answered"),
          )) + "\n")
    write(root / "docs" / "specs" / "note.md",
          "---\nid: spec-note\ntype: spec\nwork_item: K1\nstatus: draft\n"
          "owner: r-analyst\ncreated: 2026-12-02\n---\n\n# Note\n")
    osp_docs_index.rebuild(root)
    write(root / ".osp" / "roles" / "engineer" / "worklog.jsonl",
          "\n".join(json.dumps(entry) for entry in (
              {"date": "2026-12-03", "item": "K1", "summary": "a"},
              {"date": "2026-12-02", "item": "K1", "summary": "b"},
              {"date": "2026-11-01", "item": "K0", "summary": "old"},
          )) + "\n")
    write(root / ".osp" / "roles" / "am" / "worklog.jsonl",
          json.dumps({"date": "2026-12-03", "item": "K1", "summary": "am"})
          + "\n")
    write(root / ".osp" / "failures.jsonl",
          "\n".join(json.dumps(entry) for entry in (
              {"ts": "2026-12-03T08:00:00+08:00", "class": "docs_index_drift"},
              {"ts": "2026-11-01T08:00:00+08:00", "class": "gate_offline"},
          )) + "\n")
    ledger = tmp_path / "attention.jsonl"
    _, error = osp_attention.reserve(root, "proj-a", "K1", "D1",
                                     ledger=str(ledger))
    assert error is None
    return root, ledger


def test_weekly_counts_and_markdown(tmp_path):
    root, ledger = make_root(tmp_path)
    report, error = osp_metrics.weekly(root, now=NOW, ledger=str(ledger))
    assert error is None
    assert report["attention"]["open_tickets"] == 2
    assert report["attention"]["human_required"] == 2
    assert report["attention"]["by_type"] == {"product": 1, "acceptance": 1}
    assert report["attention"]["slots"]["used"] == 1
    assert report["flow"]["items"] == 3
    assert report["flow"]["done_in_window"] == 2
    assert report["flow"]["stale_doing"] == 1
    assert report["flow"]["worklog_entries"] == 3
    assert report["flow"]["roles"] == ["am", "engineer"]
    assert report["quality"]["docs_index"] == "ok"
    assert report["quality"]["failure_classes"] == {"docs_index_drift": 1}
    for heading in ("## Attention", "## Flow", "## Quality",
                    "## Retro prompts"):
        assert heading in report["markdown"]


def test_weekly_is_read_only(tmp_path):
    root, ledger = make_root(tmp_path)
    before = (root / ".osp" / "failures.jsonl").read_text(encoding="utf-8")
    osp_metrics.weekly(root, now=NOW, ledger=str(ledger))
    after = (root / ".osp" / "failures.jsonl").read_text(encoding="utf-8")
    assert before == after


def test_record_failure_appends_and_rejects_unknown_class(tmp_path):
    root, _ = make_root(tmp_path)
    event, error = osp_metrics.record_failure(
        root, "gate_offline", item="K1", detail="hook missing",
        response="restore", now=NOW)
    assert error is None
    assert event["class"] == "gate_offline"
    lines = (root / ".osp" / "failures.jsonl").read_text(
        encoding="utf-8").splitlines()
    assert json.loads(lines[-1])["class"] == "gate_offline"

    event, error = osp_metrics.record_failure(root, "not-a-class", now=NOW)
    assert event is None
    assert "unknown failure class" in error


def test_cli_weekly_json_and_failure_refusal(tmp_path, capsys):
    root, ledger = make_root(tmp_path)
    code = osp_metrics.main([
        "weekly", "--root", str(root), "--now", NOW, "--ledger", str(ledger),
        "--json",
    ])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["attention"]["open_tickets"] == 2

    code = osp_metrics.main([
        "record-failure", "--root", str(root), "--class", "nope", "--now", NOW,
    ])
    assert code == 1
    assert "REFUSED" in capsys.readouterr().err
