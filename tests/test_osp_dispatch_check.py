"""osp:dispatch-check behavior tests — real git repos and linked worktrees."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import osp_dispatch_check

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "osp_dispatch_check.py"


def _git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root),
         "-c", "user.email=test@example.com", "-c", "user.name=Test", *args],
        capture_output=True, text=True, timeout=60)


@pytest.fixture()
def repo(tmp_path):
    if shutil.which("git") is None:
        pytest.skip("git is not available")
    root = tmp_path / "repo"
    root.mkdir()
    if _git(root, "init").returncode != 0:
        pytest.skip("git init failed")
    plan = root / ".osp" / "plan.md"
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text("# Plan\n\nProject dir: %s\n" % root.as_posix(),
                    encoding="utf-8")
    _git(root, "add", ".osp/plan.md")
    if _git(root, "commit", "-m", "init").returncode != 0:
        pytest.skip("git commit failed")
    worktree = tmp_path / "K7-widget"
    result = _git(root, "worktree", "add", str(worktree),
                  "-b", "feat/K7-widget")
    if result.returncode != 0:
        pytest.skip("git worktree add failed: %s" % result.stderr)
    return root, worktree


def _statuses(report):
    return {check["name"]: check["status"] for check in report["checks"]}


def test_linked_worktree_on_the_item_branch_passes(repo):
    _, worktree = repo

    report = osp_dispatch_check.check(str(worktree), "K7")

    assert report["summary"]["fail"] == 0
    assert _statuses(report) == {"project-dir": "ok", "branch": "ok",
                                 "worktree": "ok"}


def test_wrong_item_branch_fails(repo):
    _, worktree = repo
    _git(worktree, "checkout", "-b", "feat/K8-other")

    report = osp_dispatch_check.check(str(worktree), "K7")

    assert _statuses(report)["branch"] == "fail"
    assert report["summary"]["fail"] >= 1


def test_main_checkout_fails_branch_and_worktree(repo):
    root, _ = repo

    report = osp_dispatch_check.check(str(root), "K7")

    statuses = _statuses(report)
    assert statuses["branch"] == "fail"
    assert statuses["worktree"] == "fail"


def test_missing_project_dir_fails(repo):
    _, worktree = repo
    (worktree / ".osp" / "plan.md").write_text("# Plan\n", encoding="utf-8")

    report = osp_dispatch_check.check(str(worktree), "K7")

    assert _statuses(report)["project-dir"] == "fail"


def test_receipt_path_mismatch_fails(repo):
    root, worktree = repo

    report = osp_dispatch_check.check(str(worktree), "K7",
                                      receipt=str(root))

    assert _statuses(report)["worktree"] == "fail"


def test_receipt_path_match_passes(repo):
    _, worktree = repo

    report = osp_dispatch_check.check(str(worktree), "K7",
                                      receipt=str(worktree))

    assert report["summary"]["fail"] == 0


def test_cli_exit_codes_and_json(repo):
    root, worktree = repo

    passed = subprocess.run(
        [sys.executable, str(SCRIPT), "--item", "K7",
         "--root", str(worktree), "--json"],
        capture_output=True, text=True, timeout=60)
    assert passed.returncode == 0
    report = json.loads(passed.stdout)
    assert report["summary"]["fail"] == 0

    failed = subprocess.run(
        [sys.executable, str(SCRIPT), "--item", "K7", "--root", str(root)],
        capture_output=True, text=True, timeout=60)
    assert failed.returncode == 1


def test_receipt_is_the_root_when_root_is_absent(repo, tmp_path):
    """K143: run from a foreign cwd (the bot's default workspace); the
    --worktree receipt alone must place the check."""
    _, worktree = repo

    passed = subprocess.run(
        [sys.executable, str(SCRIPT), "--item", "K7",
         "--worktree", str(worktree), "--json"],
        capture_output=True, text=True, timeout=60, cwd=str(tmp_path))
    assert passed.returncode == 0
    assert json.loads(passed.stdout)["summary"]["fail"] == 0


def test_missing_plan_detail_names_the_working_directory_remedy(repo):
    _, worktree = repo
    (worktree / ".osp" / "plan.md").unlink()

    report = osp_dispatch_check.check(str(worktree), "K7")

    project_dir = [c for c in report["checks"]
                   if c["name"] == "project-dir"][0]
    assert project_dir["status"] == "fail"
    assert "Working directory" in project_dir["detail"]
