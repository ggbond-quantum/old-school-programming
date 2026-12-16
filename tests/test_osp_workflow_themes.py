"""osp-workflow theme reorganization: one contract theme per file.

Spec: docs/specs/2026-12-16-osp-workflow-theme-reorganization.md. The nine-file
layout exists, orca-adapter.md is gone, protocol.md keeps only the pipeline and
the merge/writeback/done gates, and every moved rule keeps exactly one owner.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WORKFLOW = REPO / "skills" / "osp-workflow"

THEME_FILES = {
    "README.md",
    "protocol.md",
    "dispatch.md",
    "delivery-git.md",
    "review.md",
    "doc-system.md",
    "worklog.md",
    "teaching.md",
    "roundtable.md",
}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def norm(text: str) -> str:
    return " ".join(text.split())


def test_nine_file_layout_and_no_orca_adapter():
    present = {p.name for p in WORKFLOW.glob("*.md")}
    assert present == THEME_FILES, present ^ THEME_FILES
    assert not (WORKFLOW / "orca-adapter.md").exists()


def test_protocol_keeps_only_pipeline_and_gates():
    text = read(WORKFLOW / "protocol.md")
    for heading in (
        "## Shared stage pipeline",
        "## Merge and accept",
        "## Writeback and close",
        "## Done gate and parent",
    ):
        assert heading in text, heading
    for moved in (
        "## Commit request",
        "## Delivery commit flow",
        "## Commit messages",
        "## Stage PR",
        "## Branch model",
        "## Merge queue",
        "## Review timing",
        "## Review matrix",
        "## Document tiers",
        "## T-large refactor lane gates",
        "## Triggers, threads, and channels",
        "## Stage handoff",
        "## Stage convergence",
        "## Placement self-check",
        "## Worker order",
        "## Presentation",
        "## Lead roles",
        "## Size history",
        "## P0 containment",
        "## Experiment checks",
        "## Experiment freeze",
        "## Handoffs",
        "## Worklog and docs index",
    ):
        assert moved not in text, moved


def test_dispatch_owns_handoff_and_the_orca_adapter():
    text = read(WORKFLOW / "dispatch.md")
    for token in (
        "## Stage handoff",
        "## Stage convergence and handoff budget",
        "## Placement self-check",
        "## Worker order",
        "The PM is the only task dispatcher in the worker layer",
        "## Presentation",
        "## Triggers, threads, and channels",
        "## Size history and route switching",
        "## Lead roles (assignment)",
        "Orca adapter",
        "one Orca workspace",
        "AM -> PM",
        "PM -> specialist",
        "No `client_interaction`",
        "There is no relay role.",
    ):
        assert token in text, token


def test_delivery_git_owns_the_commit_contract():
    text = read(WORKFLOW / "delivery-git.md")
    for token in (
        "## Commit request",
        "## Delivery commit flow",
        "## Commit messages",
        "## Stage PR",
        "## Branch model",
        "## Merge queue and cross-work-item refresh",
        "Parent-branch mode",
        "per-role session child branches are retired",
    ):
        assert token in text, token


def test_review_owns_matrices_and_severity():
    text = read(WORKFLOW / "review.md")
    for token in (
        "## Review timing",
        "## Review matrix (Feature)",
        "## Review matrix (Bug)",
        "## Review matrix (Experiment)",
        "Severity and response",
    ):
        assert token in text, token


def test_role_duty_detail_lives_in_the_shared_directory():
    duty_sentences = (
        "intake and type/size grading, the item branch/worktree, trigger drain, the merge queue, close after the client gate",
        "route execution from framing to the done signal, specialist dispatch, the review loop, the delivery commits",
    )
    dispatch = norm(read(WORKFLOW / "dispatch.md"))
    for sentence in duty_sentences:
        assert sentence in dispatch, sentence
    assert "### Router duties (`am`)" in dispatch
    assert "### Worker-lead duties (`pm`)" in dispatch
    assert "never carries router duties" in dispatch
    worklog = norm(read(WORKFLOW / "worklog.md"))
    assert "## Worklog two-commit checklist (advisory)" in worklog
    for path in WORKFLOW.glob("*.md"):
        if path.name in ("dispatch.md", "worklog.md", "README.md"):
            continue
        text = norm(read(path))
        for sentence in duty_sentences:
            assert sentence not in text, (path.name, sentence)


def test_readme_table_lists_exactly_the_theme_files():
    text = read(WORKFLOW / "README.md")
    listed = set(re.findall(r"^\| `([A-Za-z0-9._-]+\.md)` \|", text, re.M))
    assert listed == THEME_FILES, listed ^ THEME_FILES


def test_no_duplicated_sentence_between_dispatch_and_protocol():
    def sentences(path: Path) -> set[str]:
        text = norm(read(path))
        return {s.strip() for s in re.split(r"(?<=[.!?]) ", text) if len(s.strip()) >= 60}

    dispatch = sentences(WORKFLOW / "dispatch.md")
    for sibling in ("protocol.md", "delivery-git.md", "review.md"):
        overlap = dispatch & sentences(WORKFLOW / sibling)
        assert not overlap, (sibling, overlap)
