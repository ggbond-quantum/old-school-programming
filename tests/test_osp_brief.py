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
    (role / "SOUL.md").write_text(
        "# Engineer\n\n## Basics\n\nSOUL-MARKER\n", encoding="utf-8")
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


def write_manifest(root, payload, role="engineer"):
    reads = root / ".osp" / "context" / "reads"
    reads.mkdir(parents=True, exist_ok=True)
    (reads / ("%s.json" % role)).write_text(
        json.dumps(payload), encoding="utf-8")


def build(root, **overrides):
    arguments = {
        "item": "K41",
        "role": "engineer",
        "target": "Do the thing",
        "change": "Change the thing",
        "constraints": "Stay bounded",
        "may_edit": ["scripts/"],
        "evidence": "pytest -q -> green",
        "contexts": [".osp/context/architecture.md"],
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
                    "Placement:", "## Context", "## Role package",
                    "SOUL.md + roles/engineer/role.toml"
                    " + roles/engineer/SKILL.md"):
        assert section in brief
    assert "SOUL-MARKER" in brief
    assert "PLAYBOOK-MARKER" in brief
    assert "PRIMARY-MARKER" in brief
    assert "CONTEXT-MARKER" in brief
    assert "record-7" in brief
    assert "record-3" in brief
    assert "record-2" not in brief
    assert "record-1" not in brief
    assert "REPO-SECRET-MARKER" not in brief
    assert len(brief) <= osp_brief.MAX_BRIEF_CHARS


def test_soul_is_embedded_before_toml_and_skill(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    assert brief.index("SOUL-MARKER") < brief.index('id = "engineer"')
    assert brief.index('id = "engineer"') < brief.index("PLAYBOOK-MARKER")


def test_refuses_missing_soul(tmp_path):
    root = make_project(tmp_path)
    (root / "roles" / "engineer" / "SOUL.md").unlink()
    brief, error = build(root)
    assert brief is None
    assert "SOUL.md" in error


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
    brief, error = build(root, contexts=["docs/specs/spec.md"])
    assert brief is None
    assert "under .osp/context" in error


def test_repeatable_context_renders_one_section_per_excerpt(tmp_path):
    root = make_project(tmp_path)
    extra = root / ".osp" / "context" / "glossary.md"
    extra.write_text("GLOSSARY-MARKER\n", encoding="utf-8")
    brief, error = build(root, contexts=[
        ".osp/context/architecture.md", ".osp/context/glossary.md"])
    assert error is None
    assert "CONTEXT-MARKER" in brief
    assert "GLOSSARY-MARKER" in brief
    assert brief.count("### Context excerpt") == 2


def test_reads_manifest_injects_paths_not_content(tmp_path):
    root = make_project(tmp_path)
    target = root / "docs" / "sad" / "view.md"
    target.parent.mkdir(parents=True)
    target.write_text("READS-TARGET-MARKER\n", encoding="utf-8")
    write_manifest(root, {"role": "engineer",
                          "reads": ["docs/sad/view.md"]})
    brief, error = build(root)
    assert error is None
    assert "### Role reads" in brief
    assert "docs/sad/view.md" in brief
    assert "READS-TARGET-MARKER" not in brief
    assert "Before starting" in brief


def test_reads_manifest_missing_or_empty_changes_nothing(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    assert "### Role reads" not in brief
    write_manifest(root, {"role": "engineer", "reads": []})
    brief, error = build(root)
    assert error is None
    assert "### Role reads" not in brief


def test_reads_manifest_deduplicates(tmp_path):
    root = make_project(tmp_path)
    target = root / "docs" / "sad" / "view.md"
    target.parent.mkdir(parents=True)
    target.write_text("x\n", encoding="utf-8")
    write_manifest(root, {"role": "engineer",
                          "reads": ["docs/sad/view.md", "docs/sad/view.md"]})
    brief, error = build(root)
    assert error is None
    assert brief.count("docs/sad/view.md") == 1


def test_reads_manifest_refuses_role_mismatch(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "reviewer", "reads": []})
    brief, error = build(root)
    assert brief is None
    assert "role" in error


def test_reads_manifest_refuses_invalid_json(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer"})
    (root / ".osp" / "context" / "reads" / "engineer.json").write_text(
        "{not json", encoding="utf-8")
    brief, error = build(root)
    assert brief is None
    assert "reads manifest" in error


def test_reads_manifest_refuses_absolute_path(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer",
                          "reads": ["E:/elsewhere/secret.md"]})
    brief, error = build(root)
    assert brief is None
    assert "E:/elsewhere/secret.md" in error


def test_reads_manifest_refuses_parent_escape(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer",
                          "reads": ["../outside/secret.md"]})
    brief, error = build(root)
    assert brief is None
    assert "../outside/secret.md" in error


def test_reads_manifest_refuses_missing_file(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer",
                          "reads": ["docs/gone.md"]})
    brief, error = build(root)
    assert brief is None
    assert "docs/gone.md" in error


def test_reads_manifest_refuses_over_cap(tmp_path):
    root = make_project(tmp_path)
    paths = []
    for number in range(osp_brief.MAX_READS + 1):
        relative = "docs/file-%d.md" % number
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x\n", encoding="utf-8")
        paths.append(relative)
    write_manifest(root, {"role": "engineer", "reads": paths})
    brief, error = build(root)
    assert brief is None
    assert str(osp_brief.MAX_READS) in error


def test_cli_refusal_exits_nonzero(tmp_path):
    root = make_project(tmp_path, status="backlog")
    code = osp_brief.main([
        "--item", "K41", "--role", "engineer", "--target", "t",
        "--change", "c", "--may-edit", "scripts/", "--evidence", "e",
        "--root", str(root),
    ])
    assert code == 1
