"""Bounded worker-brief tests for scripts/osp_brief.py."""

import json

from scripts import osp_brief, osp_board, osp_roles


def write_bundle(tmp_path, root, marker="SOUL-MARKER"):
    """The OSP bundle: roles/<id>/SOUL.md is the only role document."""
    bundle = tmp_path / "bundle"
    role = bundle / "roles" / "engineer"
    role.mkdir(parents=True, exist_ok=True)
    (role / "SOUL.md").write_text(
        "# Engineer\n\n## Basics\n\n%s\n" % marker, encoding="utf-8")
    (root / ".osp" / "install.json").write_text(
        json.dumps({"osp_root": str(bundle)}), encoding="utf-8")
    return bundle


def make_project(tmp_path, status="doing", primary="docs/specs/spec.md",
                 context_size=0, with_package=True):
    root = tmp_path / "project"
    root.mkdir(parents=True, exist_ok=True)
    (root / ".osp").mkdir()
    if with_package:
        write_bundle(tmp_path, root)
    osp_board.save(root, [{
        "id": "K41", "task": "Phase 3", "type": "feature", "status": status,
        "primary_doc": primary, "updated": "2026-12-02", "note": "",
    }])
    if primary:
        doc = root / primary
        doc.parent.mkdir(parents=True)
        doc.write_text(
            "---\nid: spec-x\ntype: spec\nwork_item: K41\nstatus: draft\n"
            "owner: pm\ncreated: 2026-12-02\n---\n\n# Spec\n\n"
            "PRIMARY-MARKER\n\n- [ ] one criterion\n",
            encoding="utf-8")
    worklog = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    worklog.parent.mkdir(parents=True, exist_ok=True)
    records = [
        {"date": "2026-12-0%d" % number,
         "item": "K40" if number == 2 else "K41",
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
    (tmp_path / "wt-K41").mkdir(exist_ok=True)  # the placement of record
    return root


def write_manifest(root, payload, role="engineer"):
    manifests = root / ".osp" / "context" / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    (manifests / ("%s.json" % role)).write_text(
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
        "placement": str(root.parent / "wt-K41"),
    }
    arguments.update(overrides)
    return osp_brief.build(root, **arguments)


def test_brief_has_required_sections_and_only_the_context_files(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    for section in ("# Worker Brief — K41 / engineer", "Target:",
                    "Change:", "Constraints:", "May edit:", "Done evidence:",
                    "## Working directory", "## Context",
                    "- Role package: roles/engineer/SOUL.md",
                    "## Role soul (SOUL.md)"):
        assert section in brief
    assert "bundle" in brief
    assert "SOUL-MARKER" in brief
    assert "PRIMARY-MARKER" in brief
    assert "CONTEXT-MARKER" in brief
    assert "record-7" in brief
    assert "record-3" in brief
    assert "record-2" not in brief
    assert "record-1" not in brief
    assert "REPO-SECRET-MARKER" not in brief
    assert len(brief) <= osp_brief.MAX_BRIEF_CHARS


def test_worklog_section_precedes_document_sections(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    assert brief.index("### Recent worklog") \
        < brief.index("### Primary document excerpt") \
        < brief.index("### Context excerpt")


def test_soul_is_embedded_before_the_report_contract(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    assert brief.index("SOUL-MARKER") < brief.index("## Report contract")


def test_working_directory_section_carries_the_receipt_and_cd(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    assert brief.index("## Working directory") < brief.index("## Task")
    receipt = str(root.parent / "wt-K41").replace("\\", "/")
    assert 'Run `cd "%s"` FIRST' % receipt in brief


def test_refuses_a_missing_placement(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root, placement="")
    assert brief is None
    assert "placement" in error


def test_refuses_a_relative_placement(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root, placement="wt-K41")
    assert brief is None
    assert "absolute" in error


def test_refuses_a_nonexistent_placement(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root, placement=str(tmp_path / "no-such-worktree"))
    assert brief is None
    assert "existing directory" in error


def test_refuses_a_role_without_a_worklog(tmp_path):
    root = make_project(tmp_path)
    (root / ".osp" / "roles" / "engineer" / "worklog.jsonl").unlink()
    brief, error = build(root)
    assert brief is None
    assert "worklog" in error


def test_project_roles_directories_are_never_read(tmp_path):
    root = make_project(tmp_path)
    for parent in (root / "roles", root / ".osp" / "roles"):
        decoy = parent / "engineer"
        decoy.mkdir(parents=True, exist_ok=True)
        (decoy / "SOUL.md").write_text("DECOY-SOUL\n", encoding="utf-8")
    brief, error = build(root)
    assert error is None
    assert "SOUL-MARKER" in brief
    assert "DECOY-SOUL" not in brief


def test_a_missing_bundle_package_does_not_refuse(tmp_path, monkeypatch):
    root = make_project(tmp_path, with_package=False)
    monkeypatch.setattr(osp_roles, "bundle_root", lambda _root: None)
    brief, error = build(root)
    assert error is None
    assert "unavailable" in brief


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
    assert "T-small" in brief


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


def test_worklog_selection_replaces_default_tail(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer",
                          "worklog": {"items": ["K40"]}})
    brief, error = build(root)
    assert error is None
    assert "### Worklog records (lead-selected)" in brief
    assert "record-2" in brief
    assert "record-7" not in brief
    assert "### Recent worklog" not in brief


def test_worklog_selectors_run_in_parallel_and_dedupe(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer", "worklog": {
        "items": ["K41"], "match": "record-2", "tail": 2}})
    brief, error = build(root)
    assert error is None
    # tail selects 6-7, items K41 selects 1,3,4,5,6,7, match selects 2
    for record in ("record-1", "record-2", "record-3", "record-4",
                   "record-5", "record-6", "record-7"):
        assert record in brief
    assert brief.count("- 2026-12-0") == 7  # 7 unique records, no duplicates


def test_worklog_zero_match_refused_with_selector_echo(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer",
                          "worklog": {"match": "no-such-thing"}})
    brief, error = build(root)
    assert brief is None
    assert "matched 0 records" in error and "no-such-thing" in error


def test_worklog_match_all_refused_over_cap(tmp_path):
    root = make_project(tmp_path)
    worklog = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    records = [{"date": "2026-12-01", "item": "K41",
                "summary": "record-%d" % number, "commit_hash": "abc%d" % number}
               for number in range(1, osp_brief.MAX_SELECTED_RECORDS + 6)]
    worklog.write_text(
        "\n".join(json.dumps(record) for record in records) + "\n",
        encoding="utf-8")
    write_manifest(root, {"role": "engineer", "worklog": {"match": "record"}})
    brief, error = build(root)
    assert brief is None
    assert str(osp_brief.MAX_SELECTED_RECORDS) in error


def test_worklog_rendering_includes_evidence_and_files_cap(tmp_path):
    root = make_project(tmp_path)
    files = ["docs/file-%d.md" % number for number in range(10)]
    record = {"date": "2026-12-08", "item": "K41", "summary": "shipped it",
              "files": files, "commit_hash": "def901",
              "evidence": "pytest -q -> 10 passed"}
    worklog = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    worklog.write_text(json.dumps(record) + "\n", encoding="utf-8")
    write_manifest(root, {"role": "engineer", "worklog": {"tail": 1}})
    brief, error = build(root)
    assert error is None
    assert "shipped it" in brief
    assert "pytest -q -> 10 passed" in brief
    assert "docs/file-7.md" in brief
    assert "docs/file-8.md" not in brief  # capped at 8 paths
    assert "+2 more" in brief
    assert "worklog.jsonl" in brief


def test_worklog_section_budget_refused(tmp_path):
    root = make_project(tmp_path)
    record = {"date": "2026-12-08", "item": "K41",
              "summary": "big" * 120, "evidence": "x" * 260}
    worklog = root / ".osp" / "roles" / "engineer" / "worklog.jsonl"
    worklog.write_text(
        "\n".join(json.dumps(dict(record, summary="r%d" % number))
                  for number in range(19)) + "\n", encoding="utf-8")
    write_manifest(root, {"role": "engineer", "worklog": {"match": "r"}})
    brief, error = build(root)
    assert brief is None
    assert "selected worklog section" in error
    assert str(osp_brief.MAX_WORKLOG_SECTION_CHARS) in error


def test_manifest_missing_or_empty_changes_nothing(tmp_path):
    root = make_project(tmp_path)
    brief, error = build(root)
    assert error is None
    assert "### Worklog records" not in brief
    write_manifest(root, {"role": "engineer"})
    brief, error = build(root)
    assert error is None
    assert "### Worklog records" not in brief


def test_manifest_refuses_legacy_reads_field(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer", "reads": ["docs/sad/view.md"]})
    brief, error = build(root)
    assert brief is None
    assert "reads" in error


def test_manifest_refuses_role_mismatch(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "reviewer", "worklog": {"tail": 1}})
    brief, error = build(root)
    assert brief is None
    assert "role" in error


def test_manifest_refuses_invalid_json(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer"})
    (root / ".osp" / "context" / "manifests" / "engineer.json").write_text(
        "{not json", encoding="utf-8")
    brief, error = build(root)
    assert brief is None
    assert "manifest" in error


def test_manifest_refuses_bad_selector_types(tmp_path):
    root = make_project(tmp_path)
    write_manifest(root, {"role": "engineer", "worklog": {"tail": -1}})
    brief, error = build(root)
    assert brief is None
    assert "tail" in error
    write_manifest(root, {"role": "engineer", "worklog": {"items": [42]}})
    brief, error = build(root)
    assert brief is None
    assert "items" in error


def test_cli_refusal_exits_nonzero(tmp_path):
    root = make_project(tmp_path, status="backlog")
    code = osp_brief.main([
        "--item", "K41", "--role", "engineer", "--target", "t",
        "--change", "c", "--may-edit", "scripts/", "--evidence", "e",
        "--root", str(root),
    ])
    assert code == 1
