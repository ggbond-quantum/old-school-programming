"""SAD type and version contract tests."""

from scripts import osp_sad_check


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_root(tmp_path, version="0.3.1", files=None):
    root = tmp_path / "repo"
    write(root / "scripts" / "version.py", 'VERSION = "%s"\n' % version)
    files = files or {
        "index.md": "---\ntype: sad\nversion: %s\napplies_to: %s\n---\n" % (
            version, version),
        "01_introduction_and_goals.md":
            "---\ntype: sad\nversion: %s\napplies_to: %s\n---\n" % (
                version, version),
    }
    for name, text in files.items():
        write(root / "docs" / "sad" / name, text)
    return root


def test_valid_sad_passes(tmp_path):
    root = make_root(tmp_path)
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
    assert "missing docs/sad/index.md" in osp_sad_check.check(root)


def test_missing_directory_is_reported(tmp_path):
    root = tmp_path / "empty"
    root.mkdir()
    assert osp_sad_check.check(root) == ["missing docs/sad/"]
