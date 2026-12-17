"""K96: the optional Serena code-intelligence skill and its pointers.

The skill must summarize the official tool catalog and every official special
guide, not merely link to them, and it must keep the OSP posture: the full
toolset is usable, only memory writes stay closed. The references are split
into a core contract, the tool/API catalog, and one document per language guide.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REF_DIR = REPO / "skills/serena/references"
GUIDES = ("cpp", "unreal-engine", "gdscript", "groovy", "ocaml", "scala")


def read_all() -> str:
    """Every reference document, normalized into one string."""
    texts = [path.read_text(encoding="utf-8") for path in sorted(REF_DIR.rglob("*.md"))]
    return " ".join(" ".join(text.split()) for text in texts)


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


def test_serena_skill_is_optional_full_access_and_agent_invoked():
    entry = (REPO / "skills/serena/SKILL.md").read_text(encoding="utf-8")
    fields = frontmatter(entry)
    assert fields["name"] == "serena"
    description = fields["description"].lower()
    assert "optional" in description
    assert "read-only" not in description
    assert "grep" in description
    body = read_all().lower()
    assert "memory writes" in body
    assert "onboarding" in body


def test_serena_references_split_core_tools_and_one_document_per_language_guide():
    entry = (REPO / "skills/serena/SKILL.md").read_text(encoding="utf-8")
    core = REF_DIR / "serena.md"
    tools = REF_DIR / "tools-and-api.md"
    assert core.is_file()
    assert tools.is_file()
    assert "references/serena.md" in entry
    assert "references/tools-and-api.md" in entry
    assert len(tools.read_text(encoding="utf-8").splitlines()) <= 160
    for name in GUIDES:
        ref = REF_DIR / "special-guides" / f"{name}.md"
        assert ref.is_file(), name
        assert f"references/special-guides/{name}.md" in entry, name
        text = ref.read_text(encoding="utf-8")
        assert len(text.splitlines()) <= 120, name
        assert "## OSP use" in text, name
        assert "## Source" in text, name
        assert "oraios.github.io/serena/03-special-guides/" in text, name
    assert (REF_DIR / "special-guides/integrations.md").is_file()


def test_serena_skill_catalogs_every_official_symbol_tool():
    body = read_all()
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
    body = read_all()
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


def test_serena_skill_opens_mutations_but_closes_memory_writes():
    body = read_all()
    for phrase in (
        "lsp.rename_symbol",
        "lsp.safe_delete_symbol",
        "debug_eval",
        "execute_shell_command",
        "jet_brains_debug",
        "create_text_file",
    ):
        assert phrase in body, phrase
    # The OSP rules section keeps memory writes closed: the write-tool names
    # appear inside the closed-boundary bullet, not as available tools.
    text = (REPO / "skills" / "serena" / "references" / "serena.md").read_text(
        encoding="utf-8"
    )
    rules = text.split("## OSP rules", 1)[1].split("\n## ", 1)[0]
    closed = rules.split("memory writes closed", 1)[1].split("\n- ", 1)[0]
    for tool in ("write_memory", "edit_memory", "rename_memory", "delete_memory"):
        assert tool in closed, tool
    assert "never" in closed


def test_serena_skill_maps_the_osp_stages():
    text = (REPO / "skills" / "serena" / "references" / "serena.md").read_text(
        encoding="utf-8"
    )
    section = text.split("## OSP stages", 1)[1].split("\n## ", 1)[0]
    stages = {}
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        stages[cells[0].lower()] = cells[2]
    for stage, tool in (
        ("root cause", "find_referencing_symbols"),
        ("refactor impact inventory", "find_implementations"),
        ("implementation", "replace_symbol_body"),
        ("review", "get_diagnostics_for_file"),
        ("refactor discovery", "find_symbol"),
    ):
        calls = [v for label, v in stages.items() if stage in label]
        assert calls, stage
        assert any(tool in c for c in calls), (stage, tool)


def test_serena_skill_keeps_the_fallback_and_evidence_rules():
    body = read_all()
    for phrase in (
        "tool: serena",
        "TDD RED/GREEN",
    ):
        assert phrase in body, phrase


def test_serena_skill_summarizes_every_special_guide():
    body = read_all()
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
    body = read_all()
    for token in (
        "compile_commands.json",
        "clangd",
        "ccls",
        "UnrealBuildTool",
        "GenerateClangDatabase",
        "generated.h",
        "workspace/symbol",
        "documentSymbol",
        "ls_jar_path",
        "ocaml-lsp-server",
        "dune",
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
    workflow = " ".join((REPO / "skills/osp-workflow/protocol.md").read_text(encoding="utf-8").split())
    triage = " ".join(
        (REPO / "skills/osp-triage/SKILL.md").read_text(encoding="utf-8").split()
    )
    for text in (workflow, triage):
        assert "skills/serena/SKILL.md" in text
    for path in (
        "skills/osp-build/SKILL.md",
        "skills/osp-refactor/SKILL.md",
    ):
        text = " ".join((REPO / path).read_text(encoding="utf-8").split()).lower()
        assert "serena" in text, path


def test_docs_list_the_serena_skill():
    readme = " ".join((REPO / "docs/README.md").read_text(encoding="utf-8").split())
    sad = " ".join((REPO / "docs/sad/05_building_block_view.md").read_text(encoding="utf-8").split())
    for text in (readme, sad):
        assert "serena" in text.lower()
