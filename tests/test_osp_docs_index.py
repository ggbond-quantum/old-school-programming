"""Tests for scripts/osp_docs_index.py: deterministic rebuild and drift checks."""

from scripts import osp_docs_index


def test_rebuild_is_deterministic_and_indexes_legacy_docs(tmp_path):
    specs = tmp_path / "docs" / "specs"
    specs.mkdir(parents=True)
    (specs / "with-front.md").write_text(
        "---\n"
        "id: spec-x\n"
        "type: spec\n"
        "work_item: K1\n"
        "status: draft\n"
        "supersedes: null\n"
        "owner: r-analyst\n"
        "created: 2026-12-02\n"
        "---\n\n# X\n",
        encoding="utf-8",
    )
    (specs / "legacy.md").write_text("# Legacy\n", encoding="utf-8")

    path = osp_docs_index.rebuild(tmp_path)
    first = path.read_text(encoding="utf-8")
    osp_docs_index.rebuild(tmp_path)
    second = path.read_text(encoding="utf-8")

    assert first == second
    assert '"doc_id":"spec-x"' in first
    assert '"doc_id":"legacy:docs/specs/legacy.md"' in first
    assert '"type":"legacy"' in first


def test_algorithms_directory_is_indexed(tmp_path):
    algorithms = tmp_path / "docs" / "algorithms"
    algorithms.mkdir(parents=True)
    (algorithms / "note.md").write_text(
        "---\nid: algorithm-x\ntype: algorithm\nwork_item: K1\n"
        "status: draft\n---\n\n# Note\n",
        encoding="utf-8",
    )
    entries = osp_docs_index.scan_docs(tmp_path)
    assert [entry["doc"] for entry in entries] == ["docs/algorithms/note.md"]
    assert entries[0]["type"] == "algorithm"


def test_check_detects_drift(tmp_path):
    specs = tmp_path / "docs" / "specs"
    specs.mkdir(parents=True)
    doc = specs / "a.md"
    doc.write_text(
        "---\nid: spec-a\ntype: spec\nstatus: draft\n---\n",
        encoding="utf-8",
    )
    osp_docs_index.rebuild(tmp_path)
    assert osp_docs_index.check(tmp_path) == 0

    doc.write_text(
        "---\nid: spec-a\ntype: spec\nstatus: accepted\n---\n",
        encoding="utf-8",
    )
    assert osp_docs_index.check(tmp_path) == 1
