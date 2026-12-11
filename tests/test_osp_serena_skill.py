"""K96: the optional Serena code-intelligence skill and its pointers.

The skill must summarize the official tool catalog and every official special
guide, not merely link to them, and it must keep the read-only OSP posture.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def frontmatter(text: str) -> dict:
    lines = text.splitlines()
    assert lines[0].strip() == "---"
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip("'")
    return fields


def test_serena_skill_is_optional_read_only_and_agent_invoked():
    entry = (REPO / "skills/serena/SKILL.md").read_text(encoding="utf-8")
    fields = frontmatter(entry)
    assert fields["name"] == "serena"
    description = fields["description"].lower()
    assert "optional" in description
    assert "read-only" in description
    assert "not a workflow" in description
    assert "grep" in description
    body = read("skills/serena/references/serena.md").lower()
    assert "agent-invoked" in body
    assert "never `blocked`" in body
    assert "no serena writes" in body
    assert "file reads + grep" in body


def test_serena_skill_catalogs_every_official_symbol_tool():
    body = read("skills/serena/references/serena.md")
    for token in (
        "get_symbols_overview",
        "find_symbol",
        "find_declaration",
        "find_implementations",
        "find_referencing_symbols",
        "get_diagnostics_for_file",
        "get_diagnostics_for_symbol",
        "insert_after_symbol",
        "insert_before_symbol",
        "replace_symbol_body",
        "rename_symbol",
        "safe_delete_symbol",
        "restart_language_server",
    ):
        assert token in body, token


def test_serena_skill_catalogs_every_other_tool_group():
    body = read("skills/serena/references/serena.md")
    for token in (
        "jet_brains_debug",
        "jet_brains_find_declaration",
        "jet_brains_find_implementations",
        "jet_brains_find_referencing_symbols",
        "jet_brains_find_symbol",
        "jet_brains_get_symbols_overview",
        "jet_brains_inline_symbol",
        "jet_brains_list_inspections",
        "jet_brains_move",
        "jet_brains_rename",
        "jet_brains_run_inspections",
        "jet_brains_safe_delete",
        "jet_brains_type_hierarchy",
        "execute_shell_command",
        "activate_project",
        "get_current_config",
        "open_dashboard",
        "remove_project",
        "create_text_file",
        "delete_lines",
        "find_file",
        "insert_at_line",
        "list_dir",
        "read_file",
        "replace_content",
        "replace_in_files",
        "replace_lines",
        "search_for_pattern",
        "delete_memory",
        "edit_memory",
        "list_memories",
        "read_memory",
        "rename_memory",
        "write_memory",
        "list_queryable_projects",
        "query_project",
        "serena_repl",
        "initial_instructions",
        "onboarding",
        "serena_info",
    ):
        assert token in body, token


def test_serena_skill_marks_mutations_out_of_bounds():
    body = read("skills/serena/references/serena.md")
    for phrase in (
        "OSP never calls it",
        "Out — mutation",
        "Out (writes)",
        "normal file editor",
        "never call the mutation tools",
        "Execution and mutations are out",
        "lsp.rename_symbol",
        "lsp.safe_delete_symbol",
        "debug_eval",
    ):
        assert phrase in body, phrase


def test_serena_skill_maps_the_osp_stages():
    body = read("skills/serena/references/serena.md").lower()
    for token in (
        "root cause",
        "refactor impact inventory",
        "implementation",
        "review",
        "architecture scan",
        "skip serena",
    ):
        assert token in body, token


def test_serena_skill_keeps_the_fallback_and_evidence_rules():
    body = read("skills/serena/references/serena.md")
    for phrase in (
        "file reads + grep",
        "never install or",
        "reviewer stays read-only",
        "tool: serena",
        "pointers, not evidence",
        "TDD RED/GREEN",
    ):
        assert phrase in body, phrase


def test_serena_skill_summarizes_every_special_guide():
    body = read("skills/serena/references/serena.md")
    for token in (
        "C/C++",
        "Unreal Engine",
        "GDScript",
        "Groovy",
        "OCaml",
        "Scala",
        "Custom agents",
        "External language servers",
        "ChatGPT",
        "Agno",
        "LanguageServerRegistry",
        "mcpo",
        "cloudflared",
    ):
        assert token in body, token


def test_serena_skill_records_the_language_setup_caveats():
    body = read("skills/serena/references/serena.md")
    for token in (
        "compile_commands.json",
        "clangd",
        "ccls",
        "UnrealBuildTool",
        "GenerateClangDatabase",
        "generated.h",
        "6008",
        "workspace/symbol",
        "documentSymbol",
        "ls_jar_path",
        "ocaml-lsp-server",
        "dune",
        "5.2",
        "Metals",
        "BSP",
        "Bloop",
        "project_roots",
        "indexing_timeout",
        "serena project index",
        "read_only: true",
    ):
        assert token in body, token


def test_routing_and_worker_skills_point_to_serena():
    workflow = read("skills/osp-workflow/protocol.md")
    triage = read("skills/osp-triage/references/osp-triage.md")
    for text in (workflow, triage):
        assert "skills/serena/SKILL.md" in text
        assert "Serena is optional" in text
    for path in (
        "skills/osp-build/references/osp-build.md",
        "skills/osp-refactor/references/osp-refactor.md",
        "roles/engineer/SKILL.md",
    ):
        text = read(path).lower()
        assert "serena" in text, path
        assert "file reads + grep" in text, path


def test_docs_list_the_serena_skill():
    readme = read("docs/README.md")
    sad = read("docs/sad/05_building_block_view.md")
    for text in (readme, sad):
        assert "serena" in text.lower()
        assert "file reads + grep" in text
