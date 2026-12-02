"""Local branch merge-gate tests for scripts/osp_merge_gate.py."""

import json
import subprocess
from pathlib import Path

from scripts import osp_merge_gate as gate

MESSAGE = "merge: K41 Phase 3"
CONFLICT_MESSAGE = "merge: K41 conflict"
REAL_GATE = (Path(__file__).resolve().parents[1] / "scripts"
             / "osp_commit_gate.py").as_posix()


def git(root, *args, check=True):
    return subprocess.run(["git", *args], cwd=root, check=check,
                          capture_output=True, text=True)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def commit_without_hooks(root, message):
    """Commit without running the gate hooks; the fixture proves them separately."""
    empty = root.parent / "empty-hooks"
    empty.mkdir(exist_ok=True)
    git(root, "-c", "core.hooksPath=" + empty.as_posix(), "commit", "-m",
        message)


def ticket_events(ticket_id, branch, message):
    opened = {
        "ts": "2026-12-02T18:00:00+08:00", "event": "opened", "id": ticket_id,
        "item": "K41", "type": "merge", "human_required": True,
        "reversibility": "two-way", "question": "Merge %s?" % branch,
        "options": [{"label": "approve", "summary": "merge",
                     "consequence": "main moves"}],
        "recommendation": "approve", "evidence": ["commit:abc"],
        "blast_radius": "main branch", "deadline": None,
        "default_action": "block", "requester": "am", "channel": "am_chat",
        "status": "open", "merge_branch": branch, "merge_message": message,
    }
    answered = {
        "ts": "2026-12-02T18:05:00+08:00", "event": "answered",
        "id": ticket_id, "item": "K41", "answer": "approve",
        "status": "answered",
    }
    return [opened, answered]


def worklog_line(commit, summary="worker-done: build"):
    return json.dumps({
        "date": "2026-12-02", "item": "K41", "summary": summary,
        "files": ["a.py"], "commit_hash": commit,
        "session": "docs/specs/spec.md",
        "session_ref": "orca:run/R1/dispatch/w1",
        "evidence": "pytest -q -> 3 passed", "decision": None,
    })


def make_repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "commit.gpgsign", "false")
    write(root / "docs" / "specs" / "spec.md",
          "---\nid: spec-x\ntype: spec\nwork_item: K41\nstatus: draft\n"
          "owner: r-analyst\ncreated: 2026-12-02\n---\n\n# Spec\n")
    write(root / "roles" / "engineer" / "role.toml",
          '[role]\nid = "engineer"\nname = "Engineer"\n')
    write(root / ".osp" / "kanban.md",
          "# Kanban\n\n| id | task | type | status | primary_doc | updated | note |\n"
          "|---|---|---|---|---|---|---|\n"
          "| K41 | Phase 3 | feature | doing | docs/specs/spec.md | "
          "2026-12-02 |  |\n")
    git(root, "add", "-A")
    commit_without_hooks(root, "init")

    hooks = root / ".git" / "hooks"
    scripts = {
        "pre-commit": '#!/bin/sh\npython "%s" --stage pre-commit\n' % REAL_GATE,
        "commit-msg": '#!/bin/sh\npython "%s" --stage commit-msg "$1"\n' % REAL_GATE,
        "post-commit": '#!/bin/sh\npython "%s" --stage post-commit\n' % REAL_GATE,
    }
    for name, text in scripts.items():
        write(hooks / name, text)

    git(root, "checkout", "-b", "feat/x")
    write(root / "a.py", "value = 1\n")
    git(root, "add", "a.py")
    commit_without_hooks(root, "feat: change")
    commit_hash = git(root, "rev-parse", "HEAD").stdout.strip()
    git(root, "checkout", "main")

    events = (ticket_events("D3", "feat/x", MESSAGE)
              + ticket_events("D4", "feat/conflict", CONFLICT_MESSAGE))
    write(root / ".osp" / "inbox.jsonl",
          "\n".join(json.dumps(event) for event in events) + "\n")
    write(root / ".osp" / "roles" / "engineer" / "worklog.jsonl",
          worklog_line(commit_hash) + "\n")
    git(root, "add", "-A")
    commit_without_hooks(root, "state")
    return root, commit_hash


def add_conflicting_branch(root):
    git(root, "checkout", "-b", "feat/conflict")
    write(root / "a.py", "value = 'branch'\n")
    git(root, "add", "a.py")
    commit_without_hooks(root, "conflict branch")
    commit_hash = git(root, "rev-parse", "HEAD").stdout.strip()
    git(root, "checkout", "main")
    write(root / "a.py", "value = 'main'\n")
    git(root, "add", "a.py")
    commit_without_hooks(root, "main change")
    with open(root / ".osp" / "roles" / "engineer" / "worklog.jsonl", "a",
              encoding="utf-8") as handle:
        handle.write(worklog_line(commit_hash) + "\n")
    git(root, "add", "-A")
    commit_without_hooks(root, "state 2")
    return commit_hash


def test_check_passes_for_an_approved_ticket(tmp_path):
    root, commit = make_repo(tmp_path)
    report, error = gate.check(root, "K41", "feat/x", commit, "D3",
                               MESSAGE, ["a.py"])
    assert error is None
    assert report["files"] == ["a.py"]
    assert report["ticket"] == "D3"
    assert report["checks"][0] == "commit-gate"


def test_defaults_to_master_when_main_is_absent(tmp_path):
    root, commit = make_repo(tmp_path)
    git(root, "branch", "-m", "main", "master")
    report, error = gate.check(root, "K41", "feat/x", commit, "D3",
                               MESSAGE, ["a.py"])
    assert error is None, error
    assert report["main"] == "master"


def test_missing_ticket_is_refused(tmp_path):
    root, commit = make_repo(tmp_path)
    report, error = gate.check(root, "K41", "feat/x", commit, "D9",
                               MESSAGE, ["a.py"])
    assert report is None
    assert "not found" in error


def test_mismatched_merge_message_is_refused(tmp_path):
    root, commit = make_repo(tmp_path)
    report, error = gate.check(root, "K41", "feat/x", commit, "D3",
                               "merge: something else", ["a.py"])
    assert report is None
    assert "does not match" in error


def test_offline_gate_is_refused(tmp_path):
    root, commit = make_repo(tmp_path)
    (root / ".git" / "hooks" / "pre-commit").unlink()
    report, error = gate.check(root, "K41", "feat/x", commit, "D3",
                               MESSAGE, ["a.py"])
    assert report is None
    assert "gate offline" in error


def test_out_of_scope_file_is_refused(tmp_path):
    root, commit = make_repo(tmp_path)
    report, error = gate.check(root, "K41", "feat/x", commit, "D3",
                               MESSAGE, ["lib/"])
    assert report is None
    assert "outside the brief scope" in error


def test_conflicting_branch_is_refused(tmp_path):
    root, _ = make_repo(tmp_path)
    commit = add_conflicting_branch(root)
    report, error = gate.check(root, "K41", "feat/conflict", commit, "D4",
                               CONFLICT_MESSAGE, ["a.py"])
    assert report is None
    assert "merge conflicts" in error


def test_merge_without_approval_does_not_move_main(tmp_path):
    root, commit = make_repo(tmp_path)
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    report, error = gate.merge(root, "K41", "feat/x", commit, "D9",
                               MESSAGE, ["a.py"])
    assert report is None
    assert "not found" in error
    assert git(root, "rev-parse", "HEAD").stdout.strip() == head


def test_merge_no_ff_and_records_the_event(tmp_path):
    root, commit = make_repo(tmp_path)
    report, error = gate.merge(root, "K41", "feat/x", commit, "D3",
                               MESSAGE, ["a.py"])
    assert error is None
    merge_commit = report["merge_commit"]
    assert git(root, "log", "-1", "--format=%s").stdout.strip() == MESSAGE
    parents = git(root, "show", "-s", "--format=%P", "HEAD").stdout.split()
    assert len(parents) == 2
    worklog = root / ".osp" / "roles" / "am" / "worklog.jsonl"
    lines = [json.loads(line) for line in
             worklog.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert lines[-1]["commit_hash"] == merge_commit
    assert lines[-1]["decision"] == "merge"
    assert report["record"]["status"] == "recorded"
    assert (root / ".osp" / "docs" / "index.jsonl").is_file()
