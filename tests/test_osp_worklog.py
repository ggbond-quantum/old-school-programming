"""Schema-v2 writer and dual-read worklog tests (K68).

Covers scripts/osp_worklog.py plus its three consumers: evidence_for_commit
in osp_events.py, the brief worklog tail/injection, and the weekly metrics
date filter. Worklog records are history: the byte-identity guard proves the
writer only ever appends.
"""

import json
import re

from scripts import osp_brief, osp_board, osp_events, osp_metrics, osp_worklog

METRICS_NOW = "2026-12-03T12:00:00+08:00"


def make_project(tmp_path):
    """A minimal project with an engineer worklog and a doing board row."""
    root = tmp_path / "project"
    (root / ".osp").mkdir(parents=True)
    bundle = tmp_path / "bundle"
    role = bundle / "roles" / "engineer"
    role.mkdir(parents=True)
    (role / "SOUL.md").write_text("# Engineer\n\nSOUL\n", encoding="utf-8")
    (role / "SKILL.md").write_text("# Engineer\n\nPLAYBOOK\n", encoding="utf-8")
    (root / ".osp" / "install.json").write_text(
        json.dumps({"osp_root": str(bundle)}), encoding="utf-8")
    osp_board.save(root, [{
        "id": "K68", "task": "Worklog skill", "type": "feature",
        "status": "doing", "primary_doc": "docs/specs/spec.md",
        "updated": "2026-12-06", "note": "",
    }])
    doc = root / "docs" / "specs" / "spec.md"
    doc.parent.mkdir(parents=True)
    doc.write_text(
        "---\nid: spec-x\ntype: spec\nwork_item: K68\nstatus: draft\n"
        "owner: pm\ncreated: 2026-12-06\n---\n\n# Spec\n",
        encoding="utf-8")
    return root


def worklog_path(root, role="engineer"):
    return root / ".osp" / "roles" / role / "worklog.jsonl"


def raw_records(root, role="engineer"):
    path = worklog_path(root, role)
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


V2_KEYS = {"date", "role_id", "item", "summary", "files", "commit",
           "evidence", "session", "spec", "orca_session_id", "worktree_id",
           "decision", "event"}


def test_worker_done_writes_a_schema_v2_record(tmp_path):
    root = make_project(tmp_path)
    _, error = osp_events.apply(
        root, "worker-start", item="K68", role="engineer", run="R1",
        dispatch="w1", summary="build the worklog skill")
    assert error is None
    result, error = osp_events.apply(
        root, "worker-done", item="K68", role="engineer", run="R1",
        dispatch="w1", summary="skill written", files=["skills/osp-workflow/osp-worklog.md"],
        commit="abc1234", evidence="pytest -q -> 84 passed")
    assert error is None
    records = raw_records(root)
    assert len(records) == 2
    for record in records:
        assert set(record) == V2_KEYS
    done = records[-1]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", done["date"])
    assert done["role_id"] == "engineer"
    assert done["item"] == "K68"
    assert done["commit"] == "abc1234"
    assert done["evidence"] == "pytest -q -> 84 passed"
    assert done["orca_session_id"] == "orca:run/R1/dispatch/w1"
    assert done["worktree_id"] == ""  # no worktree in context
    assert done["spec"] == ""
    assert done["session"] == ""
    assert done["decision"] is None
    assert done["event"] == "worker-done"
    assert records[0]["event"] == "worker-start"
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", records[0]["date"])


def test_worklog_is_append_only_and_never_rewrites(tmp_path):
    root = make_project(tmp_path)
    legacy = {"date": "2026-10-28", "item": "K12", "summary": "legacy delivery",
              "files": ["a.py"], "commit_hash": "1234567",
              "session_ref": "orca:run/run-7/dispatch/w1",
              "evidence": "pytest -q -> 3 passed", "decision": None,
              "run_id": "run-7"}
    path = worklog_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(legacy, sort_keys=True) + "\n", encoding="utf-8")
    before = path.read_bytes()
    _, error = osp_events.apply(
        root, "worker-done", item="K68", role="engineer", run="R1",
        dispatch="w1", summary="new record", commit="abc1234",
        evidence="pytest -q -> 1 passed")
    assert error is None
    after = path.read_bytes()
    assert after.startswith(before)  # append-only: existing bytes untouched
    lines = after.decode(encoding="utf-8").splitlines()
    assert json.loads(lines[0]) == legacy  # legacy record byte-for-byte


def test_normalize_record_resolves_all_generations():
    legacy = {"run_id": "run-7", "date": "2026-10-28", "item": "K12",
              "summary": "legacy delivery", "files": ["a.py"],
              "commit_hash": "1234567",
              "session_ref": "orca:run/run-7/dispatch/w1",
              "evidence": "pytest -q -> 3 passed"}
    view = osp_worklog.normalize_record(legacy)
    assert view["commit"] == "1234567"
    assert view["orca_session_id"] == "orca:run/run-7/dispatch/w1"
    assert view["date"] == "2026-10-28"  # date-only passes through raw
    assert view["item"] == "K12"
    assert view["role_id"] == ""  # legacy records carry no role_id
    assert view["event"] == ""  # legacy records carry no event field
    assert set(view) == V2_KEYS

    v2 = {"date": "2026-12-06T10:32", "role_id": "engineer", "item": "K68",
          "summary": "shipped", "files": ["b.py"], "commit": "abc7788",
          "evidence": "pytest -q -> 1 passed", "session": "docs/specs/x.md",
          "spec": "docs/specs/x.md", "orca_session_id": "orca:run/R2/dispatch/w2",
          "worktree_id": "folder:9", "decision": None, "event": "worker-done"}
    view = osp_worklog.normalize_record(v2)
    assert view["event"] == "worker-done"
    assert view["commit"] == "abc7788"
    assert view["orca_session_id"] == "orca:run/R2/dispatch/w2"
    assert view["date"] == "2026-12-06T10:32"
    assert view["role_id"] == "engineer"
    assert view["worktree_id"] == "folder:9"
    assert osp_worklog.record_day(view) == "2026-12-06"
    assert osp_worklog.record_day(legacy) == "2026-10-28"


def test_evidence_for_commit_matches_legacy_and_v2_records(tmp_path):
    root = tmp_path / "repo"
    path = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text(
        "\n".join(json.dumps(record) for record in (
            # earliest generation: run_id era, date-only, commit_hash
            {"run_id": "run-7", "date": "2026-10-28", "item": "K12",
             "summary": "legacy delivery", "commit_hash": "1234567abcdef",
             "evidence": "pytest -q -> 3 passed"},
            # schema v2: minute-stamp, role_id, commit
            {"date": "2026-12-06T10:32", "role_id": "engineer", "item": "K68",
             "summary": "v2 delivery", "commit": "abc7788",
             "evidence": "pytest -q -> 84 passed"},
        )) + "\n", encoding="utf-8")
    found = osp_events.evidence_for_commit(root, "K12", "1234567abcdef0000")
    assert found is not None
    assert found["commit"] == "1234567abcdef"
    found = osp_events.evidence_for_commit(root, "K68", "abc7788")
    assert found is not None
    assert found["commit"] == "abc7788"
    assert osp_events.evidence_for_commit(root, "K68", "ffff0000") is None


def test_brief_renders_v2_and_legacy_records_and_selectors(tmp_path):
    root = make_project(tmp_path)
    path = worklog_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(record) for record in (
            {"run_id": "run-7", "date": "2026-10-28", "item": "K12",
             "summary": "legacy delivery", "commit_hash": "1234567",
             "session_ref": "orca:run/run-7/dispatch/w1",
             "evidence": "pytest -q -> 3 passed"},
            {"date": "2026-12-06T10:32", "role_id": "engineer", "item": "K68",
             "summary": "v2 delivery", "commit": "abc7788",
             "evidence": "pytest -q -> 84 passed"},
        )) + "\n", encoding="utf-8")

    brief, error = osp_brief.build(
        root, item="K68", role="engineer", target="Do the thing",
        change="Change the thing", constraints="Stay bounded",
        may_edit=["skills/"], evidence="pytest -q -> green",
        placement=str(root))
    assert error is None
    assert "legacy delivery" in brief
    assert "v2 delivery" in brief
    assert "1234567" in brief  # legacy commit renders through the dual-read
    assert "abc7788" in brief

    manifests = root / ".osp" / "context" / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    (manifests / "engineer.json").write_text(
        json.dumps({"role": "engineer", "worklog": {"items": ["K68"]}}),
        encoding="utf-8")
    brief, error = osp_brief.build(
        root, item="K68", role="engineer", target="Do the thing",
        change="Change the thing", constraints="Stay bounded",
        may_edit=["skills/"], evidence="pytest -q -> green",
        placement=str(root))
    assert error is None
    assert "Worklog records" in brief
    assert "v2 delivery" in brief
    assert "abc7788" in brief
    assert "legacy delivery" not in brief  # items selector filtered by item

    (manifests / "engineer.json").write_text(
        json.dumps({"role": "engineer", "worklog": {"match": "legacy"}}),
        encoding="utf-8")
    brief, error = osp_brief.build(
        root, item="K68", role="engineer", target="Do the thing",
        change="Change the thing", constraints="Stay bounded",
        may_edit=["skills/"], evidence="pytest -q -> green",
        placement=str(root))
    assert error is None
    assert "legacy delivery" in brief
    assert "pytest -q -> 3 passed" in brief  # evidence included for legacy


def test_metrics_count_minute_stamp_and_date_only_alike(tmp_path):
    root = tmp_path / "repo"
    path = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text(
        "\n".join(json.dumps(record) for record in (
            {"date": "2026-12-03", "item": "K1", "summary": "date-only"},
            {"date": "2026-12-03T09:15", "role_id": "engineer",
             "item": "K1", "summary": "minute-stamp"},
            {"date": "2026-11-01", "item": "K0", "summary": "too old"},
        )) + "\n", encoding="utf-8")
    ledger = tmp_path / "attention.jsonl"
    report, error = osp_metrics.weekly(root, now=METRICS_NOW, ledger=str(ledger))
    assert error is None
    assert report["flow"]["worklog_entries"] == 2
    assert report["flow"]["roles"] == ["engineer"]
