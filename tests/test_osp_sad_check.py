"""Living-document contract tests (SAD and PRD)."""

from scripts import osp_sad_check


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


SAD_FRONT = "---\ntype: sad\nversion: %s\napplies_to: %s\n---\n"
PRD_FRONT = ("---\nid: prd-test\ntype: prd\nversion: 0.1.0\n"
             "applies_to: %s\n---\n")
PHASE_FRONT = ("---\nid: prd-2026-12-12-p1\ntype: prd\nwork_item: K1\n"
               "status: draft\nowner: pm\ncreated: 2026-12-12\n---\n")


def make_root(tmp_path, version="0.3.1", files=None):
    root = tmp_path / "repo"
    write(root / "scripts" / "version.py", 'VERSION = "%s"\n' % version)
    files = files or {
        "index.md": SAD_FRONT % (version, version) + "\n## Revision history\n",
        "01_introduction_and_goals.md": SAD_FRONT % (version, version),
    }
    for name, text in files.items():
        write(root / "docs" / "sad" / name, text)
    return root


def add_prd(root, files):
    for name, text in files.items():
        write(root / "docs" / "prd" / name, text)
    return root


def test_unrelated_prd_documents_are_ignored(tmp_path):
    root = tmp_path / "repo"
    write(root / "docs" / "prd" / "notes.md",
          "---\ntitle: Notes\n---\n\n# Notes\n")
    assert osp_sad_check.check(root) == []
    assert osp_sad_check.main(["--root", str(root)]) == 0


def test_osp_prd_is_checked_without_a_sad_directory(tmp_path):
    root = tmp_path / "repo"
    write(root / "docs" / "prd" / "2026-12-12-p1.md",
          "---\nid: prd-2026-12-12-p1\ntype: prd\n---\n")
    problems = osp_sad_check.check(root)
    assert any("docs/prd/index.md" in problem and "missing" in problem
               for problem in problems)
    assert any("2026-12-12-p1.md" in problem and "status" in problem
               for problem in problems)


def test_valid_sad_passes(tmp_path):
    root = make_root(tmp_path)
    assert osp_sad_check.check(root) == []
    assert osp_sad_check.main(["--root", str(root)]) == 0


def test_root_version_file_takes_precedence(tmp_path):
    root = make_root(tmp_path, version="0.3.1", files={
        "index.md": SAD_FRONT % ("0.1.0", "0.1.0") + "\n## Revision history\n",
        "01_introduction_and_goals.md": SAD_FRONT % ("0.1.0", "0.1.0"),
    })
    write(root / "VERSION", "0.1.0\n")
    assert osp_sad_check.read_version(root) == "0.1.0"
    assert osp_sad_check.check(root) == []


def test_scripts_version_used_when_root_version_missing(tmp_path):
    root = make_root(tmp_path, version="0.4.0")
    assert osp_sad_check.read_version(root) == "0.4.0"
    assert osp_sad_check.check(root) == []


def test_no_project_version_leaves_the_pair_uncompared(tmp_path):
    root = tmp_path / "repo"
    write(
        root / "docs" / "sad" / "index.md",
        SAD_FRONT % ("9.9.9", "9.9.9") + "\n## Revision history\n",
    )
    assert osp_sad_check.read_version(root) is None
    assert osp_sad_check.check(root) == []
    assert osp_sad_check.main(["--root", str(root)]) == 0


def test_missing_type_is_reported(tmp_path):
    root = make_root(tmp_path, files={
        "index.md": "---\nversion: 0.3.1\napplies_to: 0.3.1\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any("type must be 'sad'" in problem for problem in problems)
    assert osp_sad_check.main(["--root", str(root)]) == 1


def test_version_mismatch_is_reported(tmp_path):
    root = make_root(tmp_path, version="0.3.1", files={
        "index.md": "---\ntype: sad\nversion: 0.3.0\napplies_to: 0.3.0\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any("!= software 0.3.1" in problem for problem in problems)


def test_mixed_version_pairs_are_reported(tmp_path):
    root = make_root(tmp_path, version="0.3.1", files={
        "index.md": "---\ntype: sad\nversion: 0.3.1\napplies_to: 0.3.1\n---\n",
        "01_introduction_and_goals.md":
            "---\ntype: sad\nversion: 0.3.0\napplies_to: 0.3.0\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any("mixed version pair" in problem for problem in problems)


def test_missing_index_is_reported(tmp_path):
    root = make_root(tmp_path, files={
        "01_introduction_and_goals.md":
            "---\ntype: sad\nversion: 0.3.1\napplies_to: 0.3.1\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any("docs/sad/index.md" in problem and "missing" in problem
               for problem in problems)


def test_missing_sad_directory_is_not_applicable(tmp_path):
    root = tmp_path / "empty"
    root.mkdir()
    assert osp_sad_check.check(root) == []
    assert osp_sad_check.main(["--root", str(root)]) == 0


def test_missing_sad_revision_history_is_reported(tmp_path):
    root = make_root(tmp_path, files={
        "index.md": SAD_FRONT % ("0.3.1", "0.3.1") + "\n# SAD\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/sad/index.md" in problem and "Revision history" in problem
        for problem in problems)
    assert osp_sad_check.main(["--root", str(root)]) == 1


def test_valid_prd_passes(tmp_path):
    root = make_root(tmp_path)
    add_prd(root, {
        "index.md": PRD_FRONT % "0.3.1" + "\n# PRD\n\n## Revision history\n",
        "2026-12-12-p1.md": PHASE_FRONT,
    })
    assert osp_sad_check.check(root) == []
    assert osp_sad_check.main(["--root", str(root)]) == 0


def test_prd_file_missing_type_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "2026-12-12-p1.md": "---\nid: prd-2026-12-12-p1\nstatus: draft\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/2026-12-12-p1.md" in problem and "type" in problem
        for problem in problems)
    assert osp_sad_check.main(["--root", str(root)]) == 1


def test_prd_file_missing_id_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "2026-12-12-p1.md": "---\ntype: prd\nstatus: draft\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/2026-12-12-p1.md" in problem and "missing" in problem
        and "id" in problem
        for problem in problems)
    assert osp_sad_check.main(["--root", str(root)]) == 1


def test_prd_index_missing_version_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "index.md": "---\nid: prd-test\ntype: prd\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/index.md" in problem and "version" in problem
        for problem in problems)


def test_prd_phase_missing_status_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "2026-12-12-p1.md": "---\nid: prd-2026-12-12-p1\ntype: prd\n---\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/2026-12-12-p1.md" in problem and "status" in problem
        for problem in problems)


def test_prd_file_without_front_matter_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "index.md": PRD_FRONT % "0.3.1" + "\n## Revision history\n",
        "2026-12-12-p1.md": "# Phase 1\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/2026-12-12-p1.md" in problem and "front-matter" in problem
        for problem in problems)


def test_prd_index_missing_revision_history_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "index.md": PRD_FRONT % "0.3.1" + "\n# PRD\n",
    })
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/index.md" in problem and "Revision history" in problem
        for problem in problems)


def test_prd_missing_index_is_reported(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "business.md": PRD_FRONT % "0.3.1",
    })
    problems = osp_sad_check.check(root)
    assert any("docs/prd/index.md" in problem and "missing" in problem
               for problem in problems)


def test_prd_redirect_readme_is_ignored(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "index.md": PRD_FRONT % "0.3.1" + "\n## Revision history\n",
        "README.md": "# Archived PRD (2026-12-06)\n",
    })
    assert osp_sad_check.check(root) == []


def test_archive_active_status_is_reported(tmp_path):
    root = make_root(tmp_path)
    write(root / "docs" / "trd" / "archive" / "2026-01-01-old" / "index.md",
          "# Old\n\n- Status: active\n")
    problems = osp_sad_check.check(root)
    assert any(
        "docs/trd/archive/2026-01-01-old/index.md" in problem
        and "archived" in problem and "active" in problem
        for problem in problems)
    assert osp_sad_check.main(["--root", str(root)]) == 1


def test_prd_archive_active_status_is_reported(tmp_path):
    root = make_root(tmp_path)
    write(root / "docs" / "prd" / "archive" / "2026-01-01-old" / "index.md",
          "# Old\n\n- Status: ACTIVE\n")
    problems = osp_sad_check.check(root)
    assert any(
        "docs/prd/archive/2026-01-01-old/index.md" in problem
        and "archived" in problem and "active" in problem
        for problem in problems)


def test_archive_superseded_status_passes(tmp_path):
    root = add_prd(make_root(tmp_path), {
        "index.md": PRD_FRONT % "0.3.1" + "\n## Revision history\n",
    })
    write(root / "docs" / "trd" / "archive" / "2026-01-01-old" / "index.md",
          "- Status: superseded — see docs/sad/ (SAD 0.3.1)\n")
    write(root / "docs" / "prd" / "archive" / "2026-01-01-old" / "README.md",
          "# Archived PRD\n\n- Status: superseded\n")
    assert osp_sad_check.check(root) == []
