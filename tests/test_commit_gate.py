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


def test_request_paths_must_be_relative(tmp_path, capsys):
    root = make_repo(tmp_path)
    write_request(root, files=["/etc/passwd"])
    stage(root, "a.py")
    code, output = run(root, capsys=capsys)
    assert code == 1
    assert "project-relative" in output


def test_check_commit_message_reserved_interface():
    assert gate.check_commit_message("feat(gate): reserve message check") == []
    assert gate.check_commit_message("not a conventional message") == []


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
