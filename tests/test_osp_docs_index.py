"""Tests for scripts/osp_docs_index.py: deterministic rebuild and drift checks."""

import json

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
        "owner: pm\n"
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
    entries = [json.loads(line) for line in first.splitlines() if line.strip()]
    by_id = {entry["doc_id"]: entry for entry in entries}
    assert "spec-x" in by_id
    assert by_id["legacy:docs/specs/legacy.md"]["type"] == "legacy"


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


def test_sad_directory_infers_living_entries(tmp_path):
    sad = tmp_path / "docs" / "sad"
    (sad / "views").mkdir(parents=True)
    (sad / "index.md").write_text(
        "---\ntype: sad\nversion: 1.2.3\napplies_to: 1.2.3\n---\n\n# SAD\n",
        encoding="utf-8",
    )
    (sad / "views" / "data-and-state.md").write_text(
        "---\ntype: sad\nversion: 1.2.3\napplies_to: 1.2.3\n---\n\n# Data\n",
        encoding="utf-8",
    )

    entries = osp_docs_index.scan_docs(tmp_path)

    assert [entry["doc"] for entry in entries] == [
        "docs/sad/index.md",
        "docs/sad/views/data-and-state.md",
    ]
    for entry in entries:
        assert entry["doc_id"].startswith("sad:docs/sad/")
        assert entry["type"] == "sad"
        assert entry["status"] == "living"
        assert entry["work_item"] is None
        assert entry["version"] == "1.2.3"
        assert entry["applies_to"] == "1.2.3"


def test_sad_entry_without_type_still_infers_sad(tmp_path):
    sad = tmp_path / "docs" / "sad"
    sad.mkdir(parents=True)
    (sad / "index.md").write_text(
        "---\nversion: 1.2.3\napplies_to: 1.2.3\n---\n\n# SAD\n",
        encoding="utf-8",
    )

    entries = osp_docs_index.scan_docs(tmp_path)

    assert entries[0]["type"] == "sad"
    assert entries[0]["status"] == "living"


def test_check_without_documents_is_ok(tmp_path):
    assert osp_docs_index.check(tmp_path) == 0
    assert not (tmp_path / ".osp" / "docs" / "index.jsonl").exists()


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
