"""Bounded worker-brief tests for scripts/osp_brief.py."""

import json

from scripts import osp_brief, osp_board


def make_project(tmp_path, status="doing", primary="docs/specs/spec.md",
                 context_size=0):
    root = tmp_path / "project"
    role = root / "roles" / "engineer"
    role.mkdir(parents=True)
    (role / "role.toml").write_text(
        '[role]\nid = "engineer"\nname = "Engineer"\nrole = "Build"\n',
        encoding="utf-8")
    (role / "SKILL.md").write_text("# Engineer\n\nPLAYBOOK-MARKER\n",
                                   encoding="utf-8")
    (root / ".osp").mkdir()
    osp_board.save(root, [{
        "id": "K41", "task": "Phase 3", "type": "feature", "status": status,
        "primary_doc": primary, "updated": "2026-12-02", "note": "",
    }])
    if primary:
        doc = root / primary
        doc.parent.mkdir(parents=True)
        doc.write_text(
            "---\nid: spec-x\ntype: spec\nwork_item: K41\nstatus: draft\n"
            "owner: r-analyst\ncreated: 2026-12-02\n---\n\n# Spec\n\n"
            "PRIMARY-MARKER\n\n- [ ] one criterion\n",
            encoding="utf-8")
    worklog = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    worklog.parent.mkdir(parents=True)
    records = [
        {"date": "2026-12-0%d" % number, "item": "K41",
         "summary": "record-%d" % number, "commit_hash": "abc%d" % number}
        for number in range(1, 8)
    ]
    worklog.write_text(
        "\n".join(json.dumps(record) for record in records) + "\n",
        encoding="utf-8")
    context = root / ".osp" / "context"
    context.mkdir()
    (context / "architecture.md").write_text(
        "CONTEXT-MARKER\n" + ("x" * context_size), encoding="utf-8")
    (root / "secret.md").write_text("REPO-SECRET-MARKER\n", encoding="utf-8")
    return root


def build(root, **overrides):
    arguments = {
        "item": "K41",
        "role": "engineer",
        "target": "Do the thing",
        "change": "Change the thing",
        "constraints": "Stay bounded",
        "may_edit": ["scripts/"],
        "evidence": "pytest -q -> green",
        "context": ".osp/context/architecture.md",
        "placement": "worktree:../wt-K41",
    }
    arguments.update(overrides)
    return osp_brief.build(root, **arguments)


def test_brief_has_required_sections_and_only_the_context_files(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    for section in ("# Worker Brief — K41 / engineer", "Target:",
                    "Change:", "Constraints:", "May edit:", "Done evidence:",
                    "Placement:", "## Context", "## Role package"):
        assert section in brief
    assert "PLAYBOOK-MARKER" in brief
    assert "PRIMARY-MARKER" in brief
    assert "CONTEXT-MARKER" in brief
    assert "record-7" in brief
    assert "record-3" in brief
    assert "record-2" not in brief
    assert "record-1" not in brief
    assert "REPO-SECRET-MARKER" not in brief
    assert len(brief) <= osp_brief.MAX_BRIEF_CHARS


def test_refuses_missing_role_package(tmp_path):
    root = make_project(tmp_path)
    (root / "roles" / "engineer" / "SKILL.md").unlink()
    brief, error = build(root)
    assert brief is None
    assert "role package" in error


def test_refuses_missing_primary_document(tmp_path):
    root = make_project(tmp_path)
    (root / "docs" / "specs" / "spec.md").unlink()
    brief, error = build(root)
    assert brief is None
    assert "primary document" in error


def test_t_small_may_omit_the_primary_document(tmp_path):
    root = make_project(tmp_path, primary="")
    brief, error = build(root, size="T-small")
    assert error is None
    assert "none — T-small" in brief


def test_refuses_item_not_doing(tmp_path):
    root = make_project(tmp_path, status="backlog")
    brief, error = build(root)
    assert brief is None
    assert "not doing" in error


def test_refuses_oversized_context(tmp_path):
    root = make_project(tmp_path, context_size=osp_brief.MAX_CONTEXT_CHARS)
    brief, error = build(root)
    assert brief is None
    assert "context excerpt" in error and "limit" in error


def test_context_must_live_under_osp_context(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root, context="docs/specs/spec.md")
    assert brief is None
    assert "under .osp/context" in error


def test_cli_refusal_exits_nonzero(tmp_path):
    root = make_project(tmp_path, status="backlog")
    code = osp_brief.main([
        "--item", "K41", "--role", "engineer", "--target", "t",
        "--change", "c", "--may-edit", "scripts/", "--evidence", "e",
        "--root", str(root),
    ])
    assert code == 1
