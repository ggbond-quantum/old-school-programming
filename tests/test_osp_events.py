"""Orca event write-back tests for scripts/osp_events.py."""

import json

import pytest

from scripts import osp_board, osp_events


def write_bundle(tmp_path, root=None):
    """The OSP bundle: roles/<id>/ is the only place role documents live."""
    bundle = tmp_path / "bundle"
    role = bundle / "roles" / "engineer"
    role.mkdir(parents=True, exist_ok=True)
    (role / "SOUL.md").write_text("# Engineer\n", encoding="utf-8")
    (role / "SKILL.md").write_text("# Engineer\n", encoding="utf-8")
    if root is not None:
        (root / ".osp" / "install.json").write_text(
            json.dumps({"osp_root": str(bundle)}), encoding="utf-8")
    return bundle


def write_empty_bundle(tmp_path, root):
    """An installed bundle whose roles/ ships no role packages."""
    bundle = tmp_path / "empty-bundle"
    (bundle / "roles").mkdir(parents=True, exist_ok=True)
    (root / ".osp" / "install.json").write_text(
        json.dumps({"osp_root": str(bundle)}), encoding="utf-8")
    return bundle


def make_project(tmp_path, with_package=True):
    root = tmp_path / "project"
    (root / ".osp").mkdir(parents=True)
    if with_package:
        write_bundle(tmp_path, root)
    osp_board.save(root, [{
        "id": "K41", "task": "Phase 3", "type": "feature", "status": "doing",
        "primary_doc": "docs/specs/spec.md", "updated": "2026-12-02",
        "note": "",
    }])
    doc = root / "docs" / "specs" / "spec.md"
    doc.parent.mkdir(parents=True)
    doc.write_text(
        "---\nid: spec-x\ntype: spec\nwork_item: K41\nstatus: draft\n"
        "owner: pm\ncreated: 2026-12-02\n---\n\n# Spec\n",
        encoding="utf-8")
    return root


def records(root, role="engineer"):
    path = root / ".osp" / "roles" / role / "worklog.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def inbox(root):
    path = root / ".osp" / "inbox.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def test_worker_start_writes_worklog_and_board_note(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="build the module")
    assert error is None
    assert result["orca_session_id"] == "orca:run/R1/dispatch/w1"
    line = records(root)[-1]
    assert line["item"] == "K41"
    assert line["summary"] == "worker-start: build the module"
    assert line["orca_session_id"] == "orca:run/R1/dispatch/w1"
    row = osp_events.board_item(root, "K41")
    assert "dispatch=orca:run/R1/dispatch/w1" in row["note"]

    again, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="build the module")
    assert error is None
    assert again["status"] == "already-recorded"
    assert len(records(root)) == 1


def test_worker_start_records_worktree_id(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="build the module", worktree_id="wt-1")
    assert error is None
    assert result["orca_session_id"] == "orca:run/R1/dispatch/w1"
    line = records(root)[-1]
    assert line["worktree_id"] == "wt-1"


def test_role_package_resolves_from_the_osp_bundle(tmp_path):
    root = make_project(tmp_path, with_package=False)
    write_bundle(tmp_path, root)
    result, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1")
    assert error is None
    assert result["status"] == "recorded"


def test_project_roles_directories_are_ignored(tmp_path):
    root = make_project(tmp_path, with_package=False)
    for parent in (root / "roles", root / ".osp" / "roles"):
        decoy = parent / "engineer"
        decoy.mkdir(parents=True, exist_ok=True)
        (decoy / "SOUL.md").write_text("DECOY-SOUL\n", encoding="utf-8")
        (decoy / "SKILL.md").write_text("DECOY-SKILL\n", encoding="utf-8")
    write_empty_bundle(tmp_path, root)
    result, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1")
    assert result is None
    assert "role package" in error


def test_worker_start_refuses_a_role_without_a_package(tmp_path):
    root = make_project(tmp_path, with_package=False)
    write_empty_bundle(tmp_path, root)
    result, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1")
    assert result is None
    assert "role package" in error


def test_worker_done_records_summary_files_commit_and_evidence(tmp_path):
    root = make_project(tmp_path)
    osp_events.apply(root, "worker-start", item="K41", role="engineer",
                     run="R1", dispatch="w1")
    result, error = osp_events.apply(
        root, "worker-done", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="module built", files=["scripts/x.py"],
        commit="abc1234", evidence="pytest -q -> 5 passed")
    assert error is None
    line = records(root)[-1]
    assert line["summary"] == "worker-done: module built"
    assert line["files"] == ["scripts/x.py"]
    assert line["commit"] == "abc1234"
    assert line["evidence"] == "pytest -q -> 5 passed"
    assert "done=abc1234" in osp_events.board_item(root, "K41")["note"]


def test_ask_within_authority_is_recorded_as_a_decision(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "ask", item="K41", role="engineer",
        question="Use the existing helper?", authority="within",
        answer="yes, reuse it")
    assert error is None
    assert result["ticket"] is None
    line = records(root)[-1]
    assert line["summary"] == "ask (within authority): Use the existing helper?"
    assert line["decision"] == "yes, reuse it"
    assert inbox(root) == []


def test_ask_outside_authority_opens_one_ticket(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "ask", item="K41", role="engineer",
        question="Which scope?", authority="outside",
        options=["core", "docs"], recommendation="core")
    assert error is None
    assert result["ticket"] == "D1"
    ticket = osp_events.load_tickets(root)["D1"]
    assert ticket["type"] == "decision"
    assert ticket["status"] == "open"
    assert ticket["requester"] == "engineer"
    assert [option["label"] for option in ticket["options"]] == ["core", "docs"]

    again, error = osp_events.apply(
        root, "ask", item="K41", role="engineer",
        question="Which scope?", authority="outside",
        options=["core", "docs"], recommendation="core")
    assert error is None
    assert again["status"] == "already-open"
    assert len(inbox(root)) == 1


def test_escalation_blocks_the_item_and_opens_one_incident(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "escalation", item="K41", role="engineer",
        summary="missing credentials")
    assert error is None
    assert result["blocked"] is True
    assert osp_events.board_item(root, "K41")["status"] == "blocked"
    assert osp_events.load_tickets(root)["D1"]["type"] == "incident"
    assert records(root)[-1]["decision"] == "escalation"
    assert records(root)[-1]["event"] == "escalation"

    again, error = osp_events.apply(
        root, "escalation", item="K41", role="engineer",
        summary="missing credentials")
    assert error is None
    assert len(inbox(root)) == 1
    assert len(records(root)) == 1


def test_merge_requires_an_approved_ticket_and_records_once(tmp_path):
    root = make_project(tmp_path)
    inbox_path = root / ".osp" / "inbox.jsonl"
    opened = {
        "ts": "2026-12-02T18:00:00+08:00", "event": "opened", "id": "D3",
        "item": "K41", "type": "merge", "human_required": True,
        "reversibility": "two-way", "question": "Merge feat/x?",
        "options": [{"label": "approve", "summary": "merge",
                     "consequence": "main moves"}],
        "recommendation": "approve", "evidence": ["commit:abc"],
        "blast_radius": "main branch", "deadline": None,
        "default_action": "block", "requester": "am", "channel": "am_chat",
        "status": "open", "merge_branch": "feat/x",
        "merge_message": "merge: K41",
    }
    answered = {
        "ts": "2026-12-02T18:05:00+08:00", "event": "answered", "id": "D3",
        "item": "K41", "answer": "approve", "status": "answered",
    }
    inbox_path.write_text(
        json.dumps(opened) + "\n" + json.dumps(answered) + "\n",
        encoding="utf-8")

    result, error = osp_events.apply(
        root, "merge", item="K41", role="am", branch="feat/x", main="main",
        merge_commit="deadbeef", ticket="D3")
    assert error is None
    assert result["status"] == "recorded"
    line = records(root, "am")[-1]
    assert line["commit"] == "deadbeef"
    assert line["decision"] == "merge"
    assert line["event"] == "merge"
    assert "merge=deadbeef" in osp_events.board_item(root, "K41")["note"]
    index = root / ".osp" / "docs" / "index.jsonl"
    assert index.is_file()
    assert "docs/specs/spec.md" in index.read_text(encoding="utf-8")

    again, error = osp_events.apply(
        root, "merge", item="K41", role="am", branch="feat/x", main="main",
        merge_commit="deadbeef", ticket="D3")
    assert error is None
    assert again["status"] == "already-recorded"
    assert len(records(root, "am")) == 1


def test_merge_without_a_ticket_is_refused(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "merge", item="K41", role="am", branch="feat/x",
        merge_commit="deadbeef", ticket="")
    assert result is None
    assert "merge ticket" in error


def test_unknown_event_is_refused_and_exits_nonzero(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(root, "bogus", item="K41")
    assert result is None
    assert "unknown event" in error
    assert osp_events.main(["bogus", "--root", str(root)]) == 2


def _write_merge_ticket(root, **fields):
    opened = {
        "ts": "2026-12-02T18:00:00+08:00", "event": "opened", "id": "D3",
        "item": "K41", "type": "merge", "human_required": True,
        "reversibility": "two-way", "question": "Merge feat/x?",
        "options": [], "recommendation": "approve", "evidence": [],
        "blast_radius": "main branch", "deadline": None,
        "default_action": "block", "requester": "am", "channel": "am_chat",
        "status": "open",
    }
    opened.update(fields)
    answered = {
        "ts": "2026-12-02T18:05:00+08:00", "event": "answered", "id": "D3",
        "item": "K41", "answer": "approve", "status": "answered",
    }
    (root / ".osp" / "inbox.jsonl").write_text(
        json.dumps(opened) + "\n" + json.dumps(answered) + "\n",
        encoding="utf-8")


def test_merge_ticket_requires_merge_branch(tmp_path):
    root = make_project(tmp_path)
    _write_merge_ticket(root, merge_message="merge: K41")

    result, error = osp_events.apply(
        root, "merge", item="K41", role="am", branch="feat/x",
        merge_commit="deadbeef", ticket="D3")
    assert result is None
    assert "does not record merge_branch" in error


def test_merge_ticket_requires_merge_message(tmp_path):
    root = make_project(tmp_path)
    _write_merge_ticket(root, merge_branch="feat/x")

    result, error = osp_events.apply(
        root, "merge", item="K41", role="am", branch="feat/x",
        merge_commit="deadbeef", ticket="D3")
    assert result is None
    assert "does not record merge_message" in error


def test_recover_rehydrates_refs_tickets_and_orphans(tmp_path):
    root = make_project(tmp_path)
    osp_events.apply(root, "worker-start", item="K41", role="engineer",
                     run="R1", dispatch="w1")
    osp_events.apply(root, "ask", item="K41", role="engineer",
                     question="Which scope?", authority="outside",
                     options=["core", "docs"])
    result = osp_events.recover(root)
    assert "mode" not in result
    assert result["orca_session_ids"] == [{
        "item": "K41", "orca_session_id": "orca:run/R1/dispatch/w1"}]
    assert result["slots"] == {"used": 1, "open_tickets": ["D1"]}
    assert result["orphans"] == result["orca_session_ids"]


def _write_raw_worklog(root, role, records_list):
    path = root / ".osp" / "roles" / role / "worklog.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(record) for record in records_list) + "\n",
        encoding="utf-8")


def test_events_write_the_event_field(tmp_path):
    root = make_project(tmp_path)
    osp_events.apply(root, "worker-start", item="K41", role="engineer",
                     run="R1", dispatch="w1")
    osp_events.apply(root, "worker-done", item="K41", role="engineer",
                     run="R1", dispatch="w1", summary="module built",
                     commit="abc1234", evidence="pytest -q -> 1 passed")
    osp_events.apply(root, "ask", item="K41", role="engineer",
                     question="Reuse?", authority="within", answer="yes")
    assert [line["event"] for line in records(root)] == [
        "worker-start", "worker-done", "ask"]


def test_legacy_prefix_records_still_dedup(tmp_path):
    root = make_project(tmp_path)
    ref = "orca:run/R1/dispatch/w1"
    _write_raw_worklog(root, "engineer", [
        {"date": "2026-12-01T10:00", "role_id": "engineer", "item": "K41",
         "summary": "worker-start: legacy", "orca_session_id": ref},
        {"date": "2026-12-01T11:00", "role_id": "engineer", "item": "K41",
         "summary": "worker-done: legacy", "orca_session_id": ref,
         "commit": "abc1234", "evidence": "pytest -q -> 1 passed"},
    ])
    result, error = osp_events.apply(
        root, "worker-start", item="K41", role="engineer", run="R1",
        dispatch="w1")
    assert error is None
    assert result["status"] == "already-recorded"
    result, error = osp_events.apply(
        root, "worker-done", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="again", commit="abc1234",
        evidence="pytest -q -> 2 passed")
    assert error is None
    assert result["status"] == "already-recorded"
    assert len(records(root)) == 2  # legacy bytes untouched, nothing appended


def test_recover_detects_orphans_from_legacy_prefix_records(tmp_path):
    root = make_project(tmp_path)
    ref = "orca:run/R1/dispatch/w1"
    rows = osp_board.load(root)
    rows[0]["note"] = "dispatch=" + ref
    osp_board.save(root, rows)
    _write_raw_worklog(root, "engineer", [
        {"date": "2026-12-01T10:00", "role_id": "engineer", "item": "K41",
         "summary": "worker-start: legacy", "orca_session_id": ref},
    ])
    result = osp_events.recover(root)
    assert result["orphans"] == [{"item": "K41", "orca_session_id": ref}]


@pytest.mark.parametrize("files", (
    ["a.py,b.py"],
    ["a.py\nb.py"],
    ["f%d.py" % index for index in range(9)],
    ["E:/abs/a.py"],
))
def test_worker_done_refuses_malformed_files(tmp_path, files):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "worker-done", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="module built", files=files,
        commit="abc1234", evidence="pytest -q -> 1 passed")
    assert result is None
    assert error.startswith("REFUSED:")
    assert records(root) == []


@pytest.mark.parametrize("commit", ("xyz1234", "abc12", "ABC1234"))
def test_worker_done_refuses_a_non_hex_commit(tmp_path, commit):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "worker-done", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="module built", commit=commit,
        evidence="pytest -q -> 1 passed")
    assert result is None
    assert "hex" in error
    assert records(root) == []


def test_worker_done_without_evidence_is_refused(tmp_path):
    root = make_project(tmp_path)
    result, error = osp_events.apply(
        root, "worker-done", item="K41", role="engineer", run="R1",
        dispatch="w1", summary="module built", commit="abc1234", evidence="")
    assert result is None
    assert "evidence" in error
    assert records(root) == []


def test_append_worklog_refuses_an_empty_decision(tmp_path):
    # Private call on purpose: guards the write-layer last line of defense;
    # no public event forwards an empty decision to the writer.
    root = make_project(tmp_path)
    with pytest.raises(ValueError, match="decision"):
        osp_events._append_worklog(root, "engineer", "K41", "ask: x",
                                   decision="")
