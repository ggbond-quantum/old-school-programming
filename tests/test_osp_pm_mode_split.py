"""K100: the PM SKILL splits into Common / Direct / Relay sections.

The common delivery duties must stay mode-neutral (no "In `direct`" /
"in `relay`" branch sentences inside the Common body), the direct section
carries the AM-bot intake, completion-signal dispatch, and the merge request
to the AM, and the relay section carries the osp_brief.py L0 chain, the
`Project dir:` record, and the same client-approval rule. The stale
"default to no separate worktree" wording is retired with the K94/K95
one-branch-one-worktree contract.
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PM = (REPO / "roles" / "pm" / "SKILL.md").read_text(encoding="utf-8")

COMMON_HEADER = (
    "## Common delivery duties (both modes)"
    " — NO mode-branch sentences allowed here"
)
DIRECT_HEADER = "## Direct-mode duties"
RELAY_HEADER = "## Relay router duties"


def section(text: str, header: str) -> str:
    """Return one section's body: after its header, up to the next '## '."""
    start = text.index(header) + len(header)
    nxt = text.find("\n## ", start)
    return text[start : nxt if nxt != -1 else len(text)]


def test_pm_skill_has_the_three_mode_sections():
    assert COMMON_HEADER in PM
    assert DIRECT_HEADER in PM
    assert RELAY_HEADER in PM
    assert PM.index(COMMON_HEADER) < PM.index(DIRECT_HEADER) < PM.index(RELAY_HEADER)


def test_common_section_has_no_mode_branch_sentences():
    body = section(PM, COMMON_HEADER).lower()
    assert "in `direct`" not in body
    assert "in `relay`" not in body
    # No bare mode word either, so branch sentences cannot sneak back as prose.
    assert not re.search(r"\b(direct|relay)\b", body)


def test_direct_section_intake_and_dispatch_mechanics():
    """D2/D3: AM-bot intake with K91 stop rules, self-check fallback, signals."""
    body = section(PM, DIRECT_HEADER)
    assert "--type handoff" in body
    assert "placement self-check" in body
    assert "ROUTING_GAP" in body
    assert "never start a worker" in body
    assert "completion signal" in body


def test_direct_section_reports_merge_via_the_am():
    """D4: pm submits a merge request; the AM first-passes and decides."""
    body = section(PM, DIRECT_HEADER)
    assert "merge request" in body
    assert "first-pass" in body
    assert "one-way door" in body


def test_relay_section_keeps_the_l0_chain_and_merge_rule():
    """D5/D4: relay boot backfill, L0 sub-agents, same client-approval rule."""
    body = section(PM, RELAY_HEADER)
    assert "SOUL.md" in body
    assert "/osp-triage" in body
    assert "osp_brief.py" in body
    assert "Project dir:" in body
    assert "client-approval rule" in body


def test_stale_no_worktree_default_wording_is_gone():
    assert "default to no separate worktree" not in PM
