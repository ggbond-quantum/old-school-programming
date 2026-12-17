"""Commit-gate CLI contract: the request schema tolerates the optional item field.

Record schemas for events/docs-index/attention are covered by their own
behavioral test modules (test_osp_events / test_osp_docs_index / test_osp_attention).
"""

import json
import subprocess

from scripts import osp_commit_gate


def test_commit_request_tolerates_item_field(tmp_path, capsys):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"],
                   cwd=tmp_path, check=True)
    (tmp_path / ".osp").mkdir()
    request = {
        "role": "engineer",
        "session": "docs/specs/example.md",
        "status": "approved",
        "evidence": "pytest -> 8 passed",
        "message": "feat: example",
        "files": ["a.md"],
        "item": "K37",
    }
    (tmp_path / ".osp" / "commit-request.json").write_text(
        json.dumps(request), encoding="utf-8")
    (tmp_path / "a.md").write_text("example\n", encoding="utf-8")
    subprocess.run(["git", "add", "--", "a.md"], cwd=tmp_path, check=True)

    code = osp_commit_gate.main(
        ["--stage", "pre-commit", "--root", str(tmp_path)])

    assert code == 0
    assert capsys.readouterr().err == ""
