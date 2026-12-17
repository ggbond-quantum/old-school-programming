"""The AM dispatch norm: project dir first, one child branch per bot session.

K89 pinned the project worktree base path. K90 closed the remaining gaps:
the AM must capture the client's working directory before triage, create the
session branch explicitly with `orca worktree create`, and never nest a worker
under its own workspace with `new-child` / `new-top-level`. K94 moves
placement to Orca-native receipts: the old root-record asserts are gone, and
every role that receives a stage runs the placement self-check and asks
the user before a missing worktree or branch is created.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_am_role_requires_the_working_directory_before_triage():
    am = read("skills/osp-dispatch/SKILL.md")
    assert "Project dir:" in am
    assert "orca worktree create" in am
    assert "Worktree root" not in am


def test_triage_refuses_without_a_working_directory():
    triage = read("skills/osp-triage/SKILL.md")
    assert "Project dir:" in triage
    assert "Worktree root" not in triage


def test_dispatch_creates_the_session_branch_explicitly():
    dispatch = read("skills/osp-dispatch/SKILL.md")
    assert "orca worktree create" in dispatch
    assert "worker-start --worktree path:<path>" in dispatch
    assert "Project dir:" in dispatch
    assert "--worktree new-child" not in dispatch
    assert "--worktree new-top-level" not in dispatch


def test_dispatch_carries_the_placement_self_check():
    dispatch = read("skills/osp-dispatch/SKILL.md")
    assert "Placement self-check" in dispatch
    assert "orca worktree create" in dispatch


def test_pm_runs_the_placement_self_check():
    pm = read("skills/osp-dispatch/SKILL.md")
    assert "Placement self-check" in pm
    assert "orca worktree create" in pm
    assert "Project dir:" in pm


def test_am_runs_the_placement_self_check_as_handoff_fallback():
    am = read("skills/osp-dispatch/SKILL.md")
    assert "placement self-check" in am


def test_project_dir_replaces_the_work_dir_label():
    """K99: the record stores the project path, so the label says Project dir."""
    for path in (
        "skills/osp-triage/SKILL.md",
        "skills/osp-dispatch/SKILL.md",
    ):
        text = read(path)
        assert "Project dir:" in text, path
        assert "Work dir:" not in text, path
