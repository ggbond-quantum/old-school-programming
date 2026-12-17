"""osp:check contract tests — exits, schema, encoding, safety, drift."""

import json
import shutil
import subprocess

import pytest

from scripts import osp_board, osp_check

STATE = (
    "# OSP state\n\n"
    "| Current task | (not set) |\n"
    "| Last action | - |\n"
    "| Next step | (pending) |\n"
    "| Steps | 0 |\n"
    "| Enforcement | OBSERVING |\n"
    "| Health | (pending) |\n"
)


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _healthy(root):
    osp = root / ".osp"
    _write(osp / "contract.json", json.dumps({"mode": "OBSERVING"}))
    _write(osp / "state.md", STATE)
    _write(osp / "ledger.jsonl", "")
    osp_board.save(str(root), [])
    _write(
        osp / "capabilities.md",
        "# Capability inventory\n\n## Agents\n\n"
        "| Agent | Home | Present | Skills | Plugins | MCPs |\n"
        "|---|---|---|---|---|---|\n",
    )
    _write(
        osp / "context" / "architecture.md",
        "# Project architecture\n\n```mermaid\ngraph TD\n  ROOT[\"x\"]\n```\n",
    )
    _write(
        osp / "context" / "receipt.json",
        json.dumps({
            "generator": "osp-init L0",
            "timestamp": "2026-12-06T00:00:00",
            "files_scanned": 1,
            "dirs": 0,
            "dependency_analysis": "not_performed",
            "git_commits_total": 0,
        }),
    )
    return root


def test_healthy_project_returns_zero(tmp_path):
    result = osp_check.check(str(_healthy(tmp_path)))

    assert result["status"] == "healthy"
    assert result["exit_code"] == 0
    assert result["missing"] == []
    assert result["corrupt"] == []


def test_missing_required_returns_incomplete(tmp_path):
    root = _healthy(tmp_path)
    (root / ".osp" / "state.md").unlink()

    result = osp_check.check(str(root))

    assert result["status"] == "incomplete"
    assert result["exit_code"] == 1
    assert "state.md" in result["missing"]


def test_corrupt_contract_returns_two(tmp_path):
    root = _healthy(tmp_path)
    _write(root / ".osp" / "contract.json", "{not json")

    result = osp_check.check(str(root))

    assert result["status"] == "corrupt"
    assert result["exit_code"] == 2


def test_bom_contract_is_accepted(tmp_path):
    root = _healthy(tmp_path)
    (root / ".osp" / "contract.json").write_bytes(
        b"\xef\xbb\xbf" + json.dumps({"mode": "ARMED"}).encode("utf-8"))

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0


def test_ledger_trailing_partial_line_is_a_warning(tmp_path):
    root = _healthy(tmp_path)
    _write(root / ".osp" / "ledger.jsonl", '{"ok": 1}\n{"partial"')

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert any("ledger.jsonl" in item and "partial" in item
               for item in result["warnings"])


def test_ledger_invalid_middle_line_is_corrupt(tmp_path):
    root = _healthy(tmp_path)
    _write(root / ".osp" / "ledger.jsonl", "not-json\n{\"ok\": 1}\n")

    result = osp_check.check(str(root))

    assert result["status"] == "corrupt"
    assert result["exit_code"] == 2


def test_non_utf8_architecture_is_a_warning(tmp_path):
    root = _healthy(tmp_path)
    (root / ".osp" / "context" / "architecture.md").write_bytes(b"\xff\xfe\x00")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert any("architecture.md" in item and "UTF-8" in item
               for item in result["warnings"])


def test_non_utf8_capabilities_is_a_warning(tmp_path):
    root = _healthy(tmp_path)
    (root / ".osp" / "capabilities.md").write_bytes(b"\xff\xfe\x00")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert any("capabilities.md" in item and "UTF-8" in item
               for item in result["warnings"])


def test_drift_is_advisory(tmp_path):
    root = _healthy(tmp_path)
    receipt_path = root / ".osp" / "context" / "receipt.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    receipt["timestamp"] = "2020-01-01T00:00:00"
    receipt["dirs"] = 99
    _write(receipt_path, json.dumps(receipt))

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert any(item.startswith("drift:") for item in result["warnings"])


def test_osp_file_returns_two(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (root / ".osp").write_text("not a directory", encoding="utf-8")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 2
    assert result["unsafe"] is True


def test_symlinked_osp_returns_two(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    real = tmp_path / "real"
    real.mkdir()
    try:
        (root / ".osp").symlink_to(real, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks are not available on this platform")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 2
    assert result["unsafe"] is True


def test_symlink_refusal_is_exercised_without_platform_support(
        tmp_path, monkeypatch):
    root = _healthy(tmp_path)
    monkeypatch.setattr(osp_check.os.path, "islink", lambda _path: True)

    result = osp_check.check(str(root))

    assert result["exit_code"] == 2
    assert result["unsafe"] is True


def _git_init(root):
    if shutil.which("git") is None:
        pytest.skip("git is not available")
    proc = subprocess.run(["git", "init"], cwd=root,
                          capture_output=True, text=True)
    if proc.returncode != 0:
        pytest.skip("git init failed")


def test_fresh_git_without_commits_is_healthy_with_a_warning(tmp_path):
    root = _healthy(tmp_path)
    _git_init(root)

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert any("no commits" in item for item in result["warnings"])


def test_git_with_commits_requires_a_git_summary(tmp_path):
    root = _healthy(tmp_path)
    _git_init(root)
    (root / "app.py").write_text("print('x')\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=root, check=True,
                   capture_output=True)
    subprocess.run(
        ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test",
         "commit", "-m", "init"],
        cwd=root, check=True, capture_output=True,
    )

    result = osp_check.check(str(root))

    assert result["exit_code"] == 1
    assert "context/git-summary.md" in result["missing"]

    _write(root / ".osp" / "context" / "git-summary.md", "# digest\n")
    result = osp_check.check(str(root))
    assert result["exit_code"] == 0


def _git_repo_with_commit(root):
    _git_init(root)
    (root / "app.py").write_text("print('x')\n", encoding="utf-8")
    subprocess.run(["git", "add", "app.py"], cwd=root, check=True,
                   capture_output=True)
    subprocess.run(
        ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test",
         "commit", "-m", "init"],
        cwd=root, check=True, capture_output=True,
    )
    _write(root / ".osp" / "context" / "git-summary.md", "# digest\n")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                          capture_output=True, text=True,
                          check=True).stdout.strip()


def _worklog(root, record, role="engineer"):
    _write(root / ".osp" / "roles" / role / "worklog.jsonl",
           json.dumps(record) + "\n")


def _board_row(root, note=""):
    osp_board.save(str(root), [{"id": "K7", "title": "t", "status": "done",
                                "spec": "", "owner": "-", "type": "feature",
                                "note": note}])


def test_delivery_drift_clean_when_consistent(tmp_path):
    root = _healthy(tmp_path)
    head = _git_repo_with_commit(root)
    _worklog(root, {"item": "K7", "summary": "worker-done: fix: x",
                    "commit": head, "evidence": "pytest -q -> 1 passed",
                    "event": "worker-done"})
    _write(root / ".osp" / "commit-history" / "a-engineer.json",
           json.dumps({"item": "K7", "message": "fix: x", "role": "engineer"}))
    _board_row(root, note=f"done={head[:7]}")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert result["drift"]["delivery"] == {
        "bad_commits": 0, "unmatched_archives": 0,
        "orphan_done_notes": 0, "missing_evidence": 0}
    assert not any(item.startswith("delivery:") for item in result["warnings"])


def test_delivery_drift_warns_on_unresolvable_commit(tmp_path):
    root = _healthy(tmp_path)
    _git_repo_with_commit(root)
    _worklog(root, {"item": "K7", "summary": "worker-done: fix: x",
                    "commit": "deadbeef", "evidence": "pytest -q -> 1 passed",
                    "event": "worker-done"})

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert result["drift"]["delivery"]["bad_commits"] == 1
    assert any("deadbeef" in item and "resolve" in item
               for item in result["warnings"])


def test_delivery_drift_warns_on_unmatched_archive(tmp_path):
    root = _healthy(tmp_path)
    _write(root / ".osp" / "commit-history" / "a-engineer.json",
           json.dumps({"item": "K7", "message": "fix: x", "role": "engineer"}))

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert result["drift"]["delivery"]["unmatched_archives"] == 1
    assert any("a-engineer.json" in item and "worklog" in item
               for item in result["warnings"])


def test_delivery_drift_warns_on_orphan_done_note(tmp_path):
    root = _healthy(tmp_path)
    head = _git_repo_with_commit(root)
    # hash resolves but no worklog record exists for the item
    _board_row(root, note=f"done={head[:7]}")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert result["drift"]["delivery"]["orphan_done_notes"] == 1


def test_delivery_drift_warns_on_empty_evidence(tmp_path):
    root = _healthy(tmp_path)
    _worklog(root, {"item": "K7", "summary": "worker-done: fix: x",
                    "evidence": "", "event": "worker-done"})

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert result["drift"]["delivery"]["missing_evidence"] == 1
    assert any("K7" in item and "evidence" in item
               for item in result["warnings"])


def test_delivery_drift_skips_git_checks_outside_a_repo(tmp_path):
    root = _healthy(tmp_path)
    _worklog(root, {"item": "K7", "summary": "worker-done: fix: x",
                    "commit": "deadbeef", "evidence": "pytest -q -> 1 passed",
                    "event": "worker-done"})
    # Regression: done= notes must not be flagged as orphans outside a repo
    # when the worklog record exists; git resolution is skipped entirely.
    _board_row(root, note="done=deadbee")

    result = osp_check.check(str(root))

    assert result["exit_code"] == 0
    assert result["drift"]["delivery"]["bad_commits"] == 0
    assert result["drift"]["delivery"]["orphan_done_notes"] == 0


def test_json_output(tmp_path, capsys):
    root = _healthy(tmp_path)

    code = osp_check.main(["--root", str(root), "--json"])
    output = json.loads(capsys.readouterr().out)

    assert code == 0
    assert output["status"] == "healthy"


def test_internal_error_maps_to_two(tmp_path, capsys, monkeypatch):
    root = _healthy(tmp_path)

    def boom(_root):
        raise RuntimeError("boom")

    monkeypatch.setattr(osp_check, "check", boom)

    code = osp_check.main(["--root", str(root), "--json"])
    output = json.loads(capsys.readouterr().out)

    assert code == 2
    assert "internal error" in output["corrupt"][0]
