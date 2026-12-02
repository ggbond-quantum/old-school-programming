"""Schema fixtures for the Phase 1 file contracts."""

from scripts import osp_commit_gate


def test_inbox_ticket_has_required_fields():
    ticket = {
        "ts": "2026-12-02T17:30:00+08:00",
        "event": "opened",
        "id": "D1",
        "item": "K37",
        "type": "acceptance",
        "human_required": True,
        "reversibility": "two-way",
        "question": "Accept?",
        "options": [
            {"label": "accept", "summary": "accept", "consequence": "close"}
        ],
        "recommendation": "accept",
        "evidence": ["commit:abc"],
        "blast_radius": "none",
        "deadline": None,
        "default_action": "block",
        "requester": "reviewer",
        "channel": "am_chat",
        "status": "open",
    }
    required = {
        "ts", "event", "id", "item", "type", "human_required",
        "reversibility", "question", "options", "recommendation",
        "evidence", "blast_radius", "deadline", "default_action",
        "requester", "channel", "status",
    }
    assert required <= set(ticket)


def test_docs_index_entry_has_required_fields():
    entry = {
        "ts": "2026-12-02",
        "event": "created",
        "doc": "docs/specs/x.md",
        "doc_id": "spec-x",
        "work_item": "K37",
        "type": "spec",
        "status": "draft",
        "supersedes": None,
        "owner": "r-analyst",
        "created": "2026-12-02",
        "rev": "sha256:abc",
    }
    required = {
        "ts", "event", "doc", "doc_id", "work_item", "type",
        "status", "supersedes", "owner", "created", "rev",
    }
    assert required <= set(entry)


def test_attention_ledger_entry_has_required_fields():
    entry = {
        "ts": "2026-12-02T17:30:00+08:00",
        "event": "reserve",
        "slot_id": "s1",
        "project_id": "proj-a",
        "item": "K37",
        "ticket": "D1",
        "expires_at": "2026-12-03T17:30:00+08:00",
        "reason": "framing",
    }
    required = {
        "ts", "event", "slot_id", "project_id", "item",
        "ticket", "expires_at", "reason",
    }
    assert required <= set(entry)


def test_commit_request_tolerates_item_field():
    request = {
        "status": "approved",
        "evidence": "pytest -> 8 passed",
        "message": "feat: example",
        "files": ["a.md"],
        "item": "K37",
    }
    assert osp_commit_gate.validate_request(request, ["a.md"]) == request
