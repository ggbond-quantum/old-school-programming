"""Global attention ledger tests for scripts/osp_attention.py."""

import json
from datetime import datetime, timedelta, timezone

from scripts import osp_attention


def reserve(root, ledger, project="proj-a", item="K37", ticket="D12", **kwargs):
    return osp_attention.reserve(root, project, item, ticket,
                                 ledger=str(ledger), **kwargs)


def read_events(ledger):
    return [json.loads(line) for line in
            open(ledger, encoding="utf-8").read().splitlines() if line.strip()]


def write_inbox(root, events):
    path = root / ".osp" / "inbox.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(event) for event in events) + "\n",
                    encoding="utf-8")


def ticket(ticket_id, item, question="Question?", ts="2026-12-02T10:00:00+08:00"):
    return {
        "ts": ts, "event": "opened", "id": ticket_id, "item": item,
        "type": "product", "human_required": True, "reversibility": "two-way",
        "question": question, "options": [], "recommendation": "answer",
        "evidence": [], "blast_radius": "none", "deadline": None,
        "default_action": "block", "requester": "am", "channel": "am_chat",
        "status": "open",
    }


def test_reserve_status_release_and_idempotency(tmp_path):
    ledger = tmp_path / "attention.jsonl"
    result, error = reserve(tmp_path, ledger)
    assert error is None
    assert result["slot_id"] == "s1"
    again, error = reserve(tmp_path, ledger)
    assert error is None
    assert again["status"] == "already-reserved"
    assert again["slot_id"] == "s1"
    assert len(read_events(ledger)) == 1

    state, error = osp_attention.status(tmp_path, ledger=str(ledger))
    assert error is None
    assert state["used"] == 1
    assert state["free"] == ["s2", "s3"]

    released, error = osp_attention.release(tmp_path, slot="s1",
                                            ledger=str(ledger))
    assert error is None
    assert released["status"] == "released"
    released, error = osp_attention.release(tmp_path, slot="s1",
                                            ledger=str(ledger))
    assert error is None
    assert released["status"] == "already-released"
    state, _ = osp_attention.status(tmp_path, ledger=str(ledger))
    assert state["used"] == 0


def test_slot_limit_refuses_the_fourth_and_reuses_a_freed_slot(tmp_path):
    ledger = tmp_path / "attention.jsonl"
    assert reserve(tmp_path, ledger, item="K1", ticket="D1")[0]["slot_id"] == "s1"
    assert reserve(tmp_path, ledger, item="K2", ticket="D2")[0]["slot_id"] == "s2"
    assert reserve(tmp_path, ledger, item="K3", ticket="D3")[0]["slot_id"] == "s3"

    result, error = reserve(tmp_path, ledger, project="proj-b", item="K4",
                            ticket="D4")
    assert result is None
    assert "slots full" in error

    released, error = osp_attention.release(tmp_path, slot="s2",
                                            ledger=str(ledger))
    assert error is None
    assert released["slot_id"] == "s2"
    result, error = reserve(tmp_path, ledger, project="proj-b", item="K4",
                            ticket="D4")
    assert error is None
    assert result["slot_id"] == "s2"
    state, _ = osp_attention.status(tmp_path, ledger=str(ledger))
    assert state["used"] == 3
    assert {event["project_id"] for event in state["active"]} == {
        "proj-a", "proj-b"}


def test_expire_frees_slots_past_the_expiry(tmp_path):
    ledger = tmp_path / "attention.jsonl"
    expiry = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(
        timespec="seconds")
    result, error = reserve(tmp_path, ledger, expires_at=expiry)
    assert error is None
    later = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(
        timespec="seconds")
    expired, error = osp_attention.expire(
        tmp_path, now=later, ledger=str(ledger))
    assert error is None
    assert expired["slots"] == ["s1"]
    state, _ = osp_attention.status(tmp_path, ledger=str(ledger))
    assert state["used"] == 0
    assert any(event["event"] == "expire" for event in read_events(ledger))


def test_rebuild_reproduces_the_active_set_from_events(tmp_path):
    ledger = tmp_path / "attention.jsonl"
    reserve(tmp_path, ledger, item="K1", ticket="D1")
    reserve(tmp_path, ledger, item="K2", ticket="D2")
    osp_attention.release(tmp_path, slot="s1", ledger=str(ledger))
    rebuilt, error = osp_attention.rebuild(tmp_path, ledger=str(ledger))
    assert error is None
    assert rebuilt["used"] == 1
    assert [event["slot_id"] for event in rebuilt["active"]] == ["s2"]


def test_scan_rebuild_reports_overflow_as_queued(tmp_path):
    proj_a = tmp_path / "proj-a"
    proj_b = tmp_path / "proj-b"
    write_inbox(proj_a, [ticket("D1", "K37"), ticket("D2", "K38")])
    write_inbox(proj_b, [ticket("D1", "K39")])
    rebuilt, error = osp_attention.rebuild(
        tmp_path, scan=[str(proj_a), str(proj_b)], limit=2)
    assert error is None
    assert rebuilt["used"] == 2
    assert len(rebuilt["queued"]) == 1
    references = {(unit["project_id"], unit["item"]) for unit in rebuilt["active"]}
    assert len(references) == 2


def test_digest_uses_project_prefixed_ids_and_caps_items(tmp_path):
    proj_a = tmp_path / "proj-a"
    proj_b = tmp_path / "proj-b"
    write_inbox(proj_a, [
        ticket("D1", "K37", ts="2026-12-02T10:00:00+08:00"),
        ticket("D2", "K38", ts="2026-12-02T11:00:00+08:00"),
    ])
    write_inbox(proj_b, [ticket("D1", "K39", ts="2026-12-02T09:00:00+08:00")])
    result, error = osp_attention.digest(
        tmp_path, scan=[str(proj_a), str(proj_b)], max_items=2)
    assert error is None
    assert result["shown"] == 2
    assert any("proj-a/D" in line for line in result["items"])
    assert any("proj-b/D" in line for line in result["items"])
    assert len(result["items"]) == 2


def test_fallback_to_the_project_ledger_with_a_warning(tmp_path, monkeypatch,
                                                        capsys):
    def unwritable():
        raise OSError("simulated unwritable home")

    monkeypatch.setattr(osp_attention, "_home_ledger", unwritable)
    root = tmp_path / "proj-a"
    root.mkdir()
    result, error = osp_attention.reserve(root, "proj-a", "K37", "D12")
    assert error is None
    assert result["fallback"] is True
    assert (root / ".osp" / "attention.jsonl").is_file()
    assert "WARNING" in capsys.readouterr().err


def test_reserve_event_matches_the_trd_schema(tmp_path):
    ledger = tmp_path / "attention.jsonl"
    reserve(tmp_path, ledger)
    event = read_events(ledger)[0]
    required = {"ts", "event", "slot_id", "project_id", "item", "ticket",
                "expires_at", "reason"}
    assert required <= set(event)
    assert event["event"] == "reserve"


def test_cli_status_and_refusal(tmp_path, capsys):
    ledger = tmp_path / "attention.jsonl"
    reserve(tmp_path, ledger)
    code = osp_attention.main(["status", "--ledger", str(ledger),
                               "--root", str(tmp_path)])
    assert code == 0
    assert "1/3 slots used" in capsys.readouterr().out

    code = osp_attention.main(["reserve", "--ledger", str(ledger),
                               "--root", str(tmp_path), "--project", "proj-a",
                               "--ticket", "D9"])
    assert code == 1
    assert "REFUSED" in capsys.readouterr().err
