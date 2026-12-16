"""File-based commit gate tests (no server, no database)."""

import json
import subprocess
from pathlib import Path

import pytest

from scripts import osp_commit_gate as gate


def make_repo(tmp_path):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"],
                   cwd=tmp_path, check=True)
    (tmp_path / ".osp").mkdir()
    return tmp_path


def write_request(root, **overrides):
    data = {
        "role": "engineer",
        "session": "docs/specs/example.md",
        "message": "fix: example",
        "files": ["a.py"],
        "evidence": "uv run pytest -q -> 1 passed",
        "status": "approved",
    }
    data.update(overrides)
    (root / ".osp" / "commit-request.json").write_text(
        json.dumps(data), encoding="utf-8")
    return data


def stage(root, *names):
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "--", *names], cwd=root, check=True)


def run(root, stage_name="pre-commit", message_file=None, capsys=None):
    argv = ["--stage", stage_name, "--root", str(root)]
    if message_file is not None:
        argv.append(str(message_file))
    code = gate.main(argv)
    output = capsys.readouterr().err if capsys else ""
    return code, output


def test_missing_request_blocks(tmp_path, capsys):
    root = make_repo(tmp_path)
    stage(root, "a.py")
    code, output = run(root, capsys=capsys)
    assert code == 1
    assert "no .osp/commit-request.json" in output


def test_pending_request_blocks(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, status="pending")
    stage(root, "a.py")
    code, output = run(root, capsys=capsys)
    assert code == 1
    assert "not approved" in output


def test_empty_evidence_blocks(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, evidence="  ")
    stage(root, "a.py")
    code, output = run(root, capsys=capsys)
    assert code == 1
    assert "evidence is empty" in output


def test_extra_staged_file_blocks(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, files=["a.py"])
    stage(root, "a.py", "b.py")
    code, output = run(root, capsys=capsys)
    assert code == 1
    assert "do not match" in output


def test_approved_matching_request_passes(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, files=["a.py", "pkg/b.py"])
    stage(root, "a.py", "pkg/b.py")
    code, output = run(root, capsys=capsys)
    assert code == 0
    assert output == ""


def test_commit_msg_must_match(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, message="fix: example")
    good = root / "good.txt"
    bad = root / "bad.txt"
    good.write_text("fix: example\n", encoding="utf-8")
    bad.write_text("feat: other\n", encoding="utf-8")

    assert run(root, "commit-msg", good, capsys)[0] == 0
    code, output = run(root, "commit-msg", bad, capsys)
    assert code == 1
    assert "does not match" in output


def test_post_commit_archives_the_request(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root)
    code, _ = run(root, "post-commit", capsys=capsys)
    assert code == 0
    assert not (root / ".osp" / "commit-request.json").exists()
    archived = list((root / ".osp" / "commit-history").glob("*.json"))
    assert len(archived) == 1
    assert json.loads(archived[0].read_text(encoding="utf-8"))["role"] == "engineer"


def seed_commit(root):
    stage(root, "seed.txt")
    subprocess.run(["git", "commit", "-m", "chore: seed"], cwd=root,
                   check=True, capture_output=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                          capture_output=True, text=True,
                          check=True).stdout.strip()


def worklog_lines(root, role="engineer"):
    path = root / ".osp" / "roles" / role / "worklog.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in
            path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_post_commit_derives_worklog_and_done_note(tmp_path, capsys):
    from scripts import osp_board, osp_events

    root = make_repo(tmp_path)
    head = seed_commit(root)
    osp_board.save(root, [{"id": "K7", "title": "t", "status": "doing",
                           "spec": "", "owner": "-", "type": "feature",
                           "note": ""}])
    write_request(root, item="K7")
    code, _ = run(root, "post-commit", capsys=capsys)
    assert code == 0

    lines = worklog_lines(root)
    assert len(lines) == 1
    record = lines[0]
    assert record["event"] == "worker-done"
    assert record["item"] == "K7"
    assert record["commit"] == head
    assert record["summary"] == "worker-done: fix: example"
    assert record["files"] == ["a.py"]
    assert record["evidence"] == "uv run pytest -q -> 1 passed"
    assert f"done={head[:7]}" in osp_board.load(root)[0]["note"]
    # the merge gate's evidence lookup accepts the derived record
    assert osp_events.evidence_for_commit(root, "K7", head) is not None


def test_post_commit_derivation_is_idempotent(tmp_path, capsys):
    from scripts import osp_board

    root = make_repo(tmp_path)
    seed_commit(root)
    osp_board.save(root, [{"id": "K7", "title": "t", "status": "doing",
                           "spec": "", "owner": "-", "type": "feature",
                           "note": ""}])
    write_request(root, item="K7")
    assert run(root, "post-commit", capsys=capsys)[0] == 0
    write_request(root, item="K7", evidence="second run")
    assert run(root, "post-commit", capsys=capsys)[0] == 0
    assert len(worklog_lines(root)) == 1


def test_post_commit_derivation_failure_never_blocks(tmp_path, capsys,
                                                     monkeypatch):
    from scripts import osp_events

    def boom(*args, **kwargs):
        raise RuntimeError("worklog disk on fire")

    monkeypatch.setattr(osp_events, "_append_worklog", boom)
    root = make_repo(tmp_path)
    seed_commit(root)
    write_request(root, item="K7")
    code, output = run(root, "post-commit", capsys=capsys)
    assert code == 0
    assert "derivation skipped" in output
    assert list((root / ".osp" / "commit-history").glob("*.json"))


def test_post_commit_caps_worklog_files_at_eight(tmp_path, capsys):
    root = make_repo(tmp_path)
    seed_commit(root)
    files = [f"f{i}.py" for i in range(10)]
    write_request(root, item="K7", files=files)
    assert run(root, "post-commit", capsys=capsys)[0] == 0
    assert worklog_lines(root)[0]["files"] == files[:8]
    archived = list((root / ".osp" / "commit-history").glob("*.json"))
    assert json.loads(archived[0].read_text(encoding="utf-8"))["files"] == files


def test_post_commit_without_item_skips_derivation(tmp_path, capsys):
    root = make_repo(tmp_path)
    seed_commit(root)
    write_request(root)  # no item key
    assert run(root, "post-commit", capsys=capsys)[0] == 0
    assert worklog_lines(root) == []


def test_request_paths_must_be_relative(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, files=["/etc/passwd"])
    stage(root, "a.py")
    code, output = run(root, capsys=capsys)
    assert code == 1
    assert "project-relative" in output


def test_check_commit_message_accepts_conventional_headers():
    assert gate.check_commit_message("feat(gate): enforce message convention") == []
    assert gate.check_commit_message("chore(state): close K138") == []
    assert gate.check_commit_message(
        "fix: example\n\nBody.\n\nRefs: K138", item="K138") == []


def test_check_commit_message_rejects_historical_role_am_shape():
    # Real regression: commits 257f98a / 14a466a used this header shape.
    bad = ("role: am — record K96-K99 closure and K100/K101 intake "
           "(kanban + worklog)")
    findings = gate.check_commit_message(bad)
    assert any("type" in f for f in findings)
    assert any("72" in f for f in findings)


def test_check_commit_message_rejects_long_period_emoji_and_attribution():
    long_header = "feat: " + "x" * 67  # 73 characters
    assert any("72" in f for f in gate.check_commit_message(long_header))
    assert any("period" in f
               for f in gate.check_commit_message("fix: end with period."))
    assert any("emoji" in f for f in gate.check_commit_message("feat: ship it 🤖"))
    assert any("attribution" in f for f in gate.check_commit_message(
        "feat: x\n\nCo-Authored-By: Claude <noreply@anthropic.com>"))
    assert any("attribution" in f for f in gate.check_commit_message(
        "feat: x\n\nGenerated with Claude Code"))


def test_check_commit_message_requires_refs_footer_for_item():
    findings = gate.check_commit_message("feat: x", item="K138")
    assert any("Refs: K138" in f for f in findings)
    assert gate.check_commit_message("feat: x\n\nRefs: K138", item="K138") == []
    assert gate.check_commit_message("feat: x\n\nRefs: K999", item="K138")


def test_commit_msg_hook_enforces_convention_and_refs(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, message="feat: x\n\nRefs: K7", item="K7")
    bad = root / "bad.txt"
    bad.write_text("feat: x\n", encoding="utf-8")
    code, output = run(root, "commit-msg", bad, capsys)
    assert code == 1
    assert "Refs: K7" in output
    good = root / "good.txt"
    good.write_text("feat: x\n\nRefs: K7\n", encoding="utf-8")
    assert run(root, "commit-msg", good, capsys)[0] == 0


def test_hook_calls_gate_ignores_comments_and_echo():
    assert gate.hook_calls_gate(
        'python "x/osp_commit_gate.py" --stage pre-commit', "pre-commit")
    assert not gate.hook_calls_gate("echo osp_commit_gate", "pre-commit")
    assert not gate.hook_calls_gate(
        '# python "x/osp_commit_gate.py" --stage pre-commit', "pre-commit")
    assert not gate.hook_calls_gate(
        'python "x/osp_commit_gate.py" --stage commit-msg', "pre-commit")


def test_post_commit_archives_do_not_overwrite(tmp_path, capsys, monkeypatch):
    from datetime import datetime, timezone

    class Frozen:
        @staticmethod
        def now(tz=None):
            return datetime(2026, 12, 7, 12, 0, 0, 123456, tzinfo=timezone.utc)

    monkeypatch.setattr(gate, "datetime", Frozen)
    root = make_repo(tmp_path)
    write_request(root, evidence="first")
    assert run(root, "post-commit", capsys=capsys)[0] == 0
    write_request(root, evidence="second")
    assert run(root, "post-commit", capsys=capsys)[0] == 0

    archived = sorted((root / ".osp" / "commit-history").glob("*.json"))
    assert len(archived) == 2
    assert any(path.name.endswith("-1.json") for path in archived)
    evidence = sorted(
        json.loads(path.read_text(encoding="utf-8"))["evidence"]
        for path in archived)
    assert evidence == ["first", "second"]
