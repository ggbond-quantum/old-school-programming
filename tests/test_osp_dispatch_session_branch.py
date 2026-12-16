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
    am = read("roles/am/SKILL.md")
    assert "Project dir:" in am
    assert "working directory" in am
    assert "ask the client" in am
    assert "orca worktree create" in am
    assert "one branch and one worktree" in am
    assert "no per-role session" in am
    assert "Worktree root" not in am


def test_triage_refuses_without_a_working_directory():
    triage = read("skills/osp-triage/references/osp-triage.md")
    assert "Project dir:" in triage
    assert "ask the client" in triage
    assert "do not create" in triage
    assert "Worktree root" not in triage


def test_dispatch_creates_the_session_branch_explicitly():
    dispatch = read("skills/osp-triage/references/osp-dispatch.md")
    assert "orca worktree create" in dispatch
    assert "worker-start --worktree path:<path>" in dispatch
    assert "Project dir:" in dispatch
    assert "--worktree new-child" not in dispatch
    assert "--worktree new-top-level" not in dispatch
    assert "one worktree" in dispatch
    assert "per-role session branch" in dispatch
    assert "never reuse" in dispatch


def test_protocol_binds_one_branch_and_worktree_to_one_item():
    protocol = read("skills/osp-workflow/protocol.md")
    assert "one delivery work item = one branch = one worktree" in protocol
    assert "one worktree" in protocol
    git = read("skills/osp-workflow/delivery-git.md")
    assert "per-role session child branches are retired" in git


def test_dispatch_carries_the_placement_self_check():
    dispatch = read("skills/osp-workflow/dispatch.md")
    assert "Placement self-check" in dispatch
    assert "ask the user" in dispatch
    assert "orca worktree create" in dispatch


def test_pm_runs_the_placement_self_check():
    pm = read("roles/pm/SKILL.md")
    assert "placement self-check" in pm
    assert "orca worktree create" in pm
    assert "ask the user" in pm
    assert "Project dir:" in pm


def test_am_runs_the_placement_self_check_as_handoff_fallback():
    am = read("roles/am/SKILL.md")
    assert "placement self-check" in am
    assert "ask the user" in am


def test_project_dir_replaces_the_work_dir_label():
    """K99: the record stores the project path, so the label says Project dir."""
    for path in (
        "roles/am/SKILL.md",
        "roles/pm/SKILL.md",
        "skills/osp-triage/references/osp-triage.md",
        "skills/osp-triage/references/osp-dispatch.md",
    ):
        text = read(path)
        assert "Project dir:" in text, path
        assert "Work dir:" not in text, path
