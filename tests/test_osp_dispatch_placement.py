"""Dispatch placement follows Orca's receipts, not an OSP-side root.

Observed failure (K89 era): a bot-created worktree lived at
C:/Users/fred/orca/workspaces/jianzi/K5-component-editing while the repository
was E:/Projects/jianzi. K94 resolves this the Orca-native way: placement
follows Orca's own project settings and the `orca worktree create` receipt is
the truth; the OSP-side path contract (root record, base-path pinning, the
C: default refusal, root-escape failure) is cut. `Project dir:` stays recorded
as the repo ground truth.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_dispatch_follows_the_receipt_path():
    dispatch = read("skills/osp-workflow/dispatch.md")
    assert "receipt" in dispatch
    assert "orca worktree create" in dispatch
    assert "Project dir:" in dispatch
    assert "the receipt path is the placement of record" in dispatch
    assert "worktree-base-path" not in dispatch
    assert "USERPROFILE\\orca\\workspaces" not in dispatch
    assert "Worktree root" not in dispatch


def test_workflow_core_carries_the_receipt_rule():
    dispatch = read("skills/osp-workflow/dispatch.md")
    assert "receipt" in dispatch
    assert "worktree-base-path" not in dispatch
    assert "USERPROFILE\\orca\\workspaces" not in dispatch


def test_dispatch_leaves_placement_to_orca():
    am = read("skills/osp-workflow/dispatch.md")
    assert "receipt" in am
    assert "Project dir:" in am
    assert "worktree-base-path" not in am
    assert "USERPROFILE\\orca\\workspaces" not in am
    assert "Worktree root" not in am
