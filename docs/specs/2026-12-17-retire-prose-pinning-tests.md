---
id: spec-2026-12-17-retire-prose-pinning-tests
type: spec
work_item: null
status: satisfied
supersedes: null
owner: client
created: 2026-12-17
---

# Spec: Retire prose-pinning tests repo-wide

- Date: 2026-12-17
- Status: satisfied (2026-12-17)
- traces_to: none (test-suite policy change, no product change)
- Related ADR: [ADR 2026-12-17 retire prose-pinning tests](../adr/2026-12-17-retire-prose-pinning-tests.md) (accepted)
- Related Spec: [Spec 2026-12-17 register osp-dispatch](2026-12-17-register-osp-dispatch-skill.md) (dispatch-related test edits follow this policy)

## Goal

Remove every test that asserts an English prose sentence from a document.
Keep structure checks, script-behavior tests, and negative guards. Audit
basis: full read of all 50 `tests/test_*.py` files, 473 test functions —
**405 keep, 61 rewrite, 7 delete** (68 tests carry prose pins).

## Rewrite rule

For each MIXED test: strip the quoted-sentence assertions; keep heading /
table-row / field / relative-link / command-token / error-code checks,
negative guards, and script-behavior parts. Where the pinned rule has a
script implementation (branch model, merge gate, budgets), prefer asserting
script behavior. No replacement prose pin is created. A rewritten test that
would become empty is deleted instead.

## Delete list (7 — pure prose pins, no structural/behavioral core)

| File | Test |
|---|---|
| `test_osp_dispatch_session_branch.py` | `test_protocol_binds_one_branch_and_worktree_to_one_item` (L51) |
| `test_osp_tickets.py` | `test_bug_refactor_gates_carry_defect_path_exception` (L144) |
| `test_osp_tickets.py` | `test_refactor_lanes_allow_multiple_tickets_and_keep_one_merge` (L185) |
| `test_osp_mvp_route.py` | `test_mvp_decomposition_limits_and_foundation` (L104) |
| `test_osp_mvp_route.py` | `test_mvp_done_definition` (L117) |
| `test_osp_teaching_layer.py` | `test_teaching_contract_has_no_gate_of_its_own` (L25) |
| `test_osp_why_term_lookup.py` | `test_term_lookup_is_explain_only_and_handles_ambiguity` (L41) |

## Rewrite list (61 tests across 19 files)

| File | Rewrite | Keep unchanged |
|---|---|---|
| `test_osp_orca_adapter.py` | `adapter_contract_covers_the_whole_handoff`, `one_session_window_handles_one_item` (keep headings, arrow-chain labels, `--chat new`; drop prose tokens) | 6 (incl. both negative guards, superseded-note marker) |
| `test_osp_super_agent_layer.py` | `protocol_defines_the_two_lead_roles`, `shared_stage_five_wakes_the_ui_designer`, `am_role_is_the_router_only`, `pm_role_is_the_delivery_worker_lead`, `review_roles_are_user_invoked`, `workers_do_not_commit_and_write_worklogs`, `delivery_commit_flow_is_requirement_then_post_review_batch`, `one_work_item_uses_one_branch_and_one_worktree` (→ branch-pattern check or delete), `shared_skills_name_the_route_leads` | 3 |
| `test_osp_dispatch_placement.py` | `dispatch_follows_the_receipt_path` (drop the L25 sentence; keep `receipt` / `orca worktree create` / `Project dir:` tokens + negative guard) | 2 |
| `test_osp_dispatch_session_branch.py` | `am_role_requires_the_working_directory_before_triage`, `triage_refuses_without_a_working_directory`, `dispatch_creates_the_session_branch_explicitly`, `dispatch_carries_the_placement_self_check`, `pm_runs_the_placement_self_check`, `am_runs_the_placement_self_check_as_handoff_fallback` | 1 (+1 delete above) |
| `test_osp_feature_route.py` | `t_medium_has_a_single_document_convergence_stage`, `protocol_has_the_stage_handoff_budget` (keep stage labels/order and the budget heading) | 2 |
| `test_osp_bug_route.py` | `bug_refactor_lane_has_the_tlarge_gates` (drop "No child Ks"), `t_small_batch_and_merge_queue_contracts` (keep headings, `base:<sha>`, `stale`; drop the L151–172 sentences) | 7 |
| `test_osp_tickets.py` | `triggers_cover_the_three_lanes`, `slice_validity_and_wide_refactor_exception`, `coverage_skeleton_fields_and_ordering`, `skeleton_files_placement_naming_and_lifecycle`, `spec_template_carries_optional_child_keys`, `session_model`, `unified_slice_dispatch_pointers`, `ownership_boundaries`, `mvp_invokes_osp_tickets_and_keeps_caps` | 4 (+2 delete above) |
| `test_osp_routing.py` | `workflow_type_count_is_four` (keep negative guard; count via table rows), `init_and_evals_document_the_routing_layer` | 7 |
| `test_osp_workflow_themes.py` | `dispatch_owns_handoff_and_the_orca_adapter`, `delivery_git_owns_the_commit_contract`, `role_duty_detail_lives_in_the_shared_directory` (keep heading ownership + generic duplicate scan) | 5 |
| `test_osp_mvp_route.py` | `mvp_entry_is_a_full_workflow`, `mvp_route_modes_are_documented`, `triage_has_the_mvp_type_and_entry_checks`, `help_and_sad_record_four_workflows` | 3 (+2 delete above) |
| `test_osp_serena_skill.py` | `serena_skill_is_optional_full_access_and_agent_invoked`, `serena_skill_opens_mutations_but_closes_memory_writes`, `serena_skill_keeps_the_fallback_and_evidence_rules`, `routing_and_worker_skills_point_to_serena`, `docs_list_the_serena_skill` | 6 |
| `test_osp_architecture_lane.py` | `refactor_method_has_two_steps_and_serena`, `doc_review_contract_checks_sad_and_plain_language`, `bug_framing_contract_has_six_items_and_parent_spec` | 9 |
| `test_osp_experiment_route.py` | `diagnostic_lane_contract`, `validation_lane_contract`, `parent_handoff_lines` | 6 |
| `test_osp_refactor_route.py` | `refactor_method_keeps_the_behavior_baseline_and_batch_contract` (or convert to negative guard) | 3 |
| `test_osp_teaching_layer.py` | `osp_why_gains_repitch_and_defers_style_to_the_contract`, `osp_architecture_is_a_review_skill`, `osp_algorithm_is_a_review_skill` | 3 (+1 delete above) |
| `test_osp_roundtable.py` | `roundtable_contract_exists_with_trigger_table_and_suggestion_tier`, `party_mode_keeps_name_and_gains_effectiveness_mechanisms` | 4 |
| `test_osp_why_term_lookup.py` | `term_reference_uses_the_glossary_and_proposes_a_delta`, `missing_terms_triage_general_vs_project` | 3 (+1 delete above) |
| `test_osp_help.py` | `help_is_a_static_four_workflow_and_two_review_guide`, `help_starts_every_workflow_with_triage_and_points_to_the_boundaries` | 1 |
| `test_osp_capabilities.py` | `prose_requires_capability_fields` (→ field-name checks) | 8 |

All other 31 test files are pure structure / script-behavior / negative
guard and stay untouched (incl. `test_osp_skill_surface.py`,
`test_osp_skill_budget.py`, `test_osp_trigger.py` — its L135/145 assertions
are headings and command tokens, not prose).

## Coordination with the osp-dispatch Spec

Tests that read `skills/osp-workflow/dispatch.md` are rewritten against the
new destinations in the same pass (skill / `protocol.md` / `osp-attention`),
asserting structure and script behavior only — never re-pinning the moved
wording. `test_osp_workflow_themes.py` updates for the eight-file layout
(dispatch.md gone). The theme-reorganization invariant "moved text keeps its
pinned wording" is retired; wording may be edited freely at the destinations.

## Acceptance criteria

- [x] The ADR is accepted by the client (status `accepted`) before any test
      edit.
- [x] The 7 listed tests are deleted; no replacement prose pin exists.
- [x] The 61 listed tests are rewritten per the rewrite rule (or deleted
      when nothing structural remains); each rewritten test still fails if
      its structural/behavioral core breaks.
- [x] No test in the suite asserts a quoted English prose sentence from a
      Markdown document (spot-check: grep for sentence-shaped string
      literals in `tests/`; remaining string literals are headings, tokens,
      paths, field names, or script outputs).
- [x] Negative guards (relay / client_interaction / direct mode / retired
      roles) and the cross-file duplicate-sentence scan remain.
- [x] Full suite green after cleanup (with the osp-dispatch migration when
      implemented together); docs index and SAD checks pass.
- [x] SAD 09 decision log records the policy; the ADR index lists the ADR.

## Out of scope

- Changing any contract rule, gate, or budget (wording edits at migration
  destinations are owned by the osp-dispatch Spec).
- Rewriting script-behavior tests or adding new coverage beyond the
  `osp_dispatch_check` tests owned by the companion Spec.
- The `**Cast the room.**` anchor in `test_osp_role_surface.py` (bold-text
  anchor, borderline; may switch to a heading anchor opportunistically, not
  required).

## Verification

- `python -m pytest tests/` green; test count drops by the 7 deletions (plus
  any rewrite-become-empty deletions, recorded in the verification result).
- Grep audit: no sentence-shaped doc-prose assertions remain.

### Verification result (2026-12-17)

- The 7 listed tests deleted; the 61 listed tests rewritten; no
  rewrite-became-empty deletions beyond the 7. 21 test files changed in total
  (the 19 rewrite-list files plus `test_osp_skill_surface.py` for the
  38-skill surface and `test_osp_trigger.py` for the dispatch re-pointing).
- Full suite: 503 collected — 501 passed, 2 skipped (pre-existing platform
  symlink skips, unrelated to this cleanup).
- Grep audit: remaining string literals in `tests/` are headings, table-row
  labels, command tokens, paths, field names, error codes, or script outputs;
  no quoted doc-prose sentence assertions remain.
- Negative guards (relay / `client_interaction` / direct mode / retired
  roles) and the cross-entry duplicate-sentence scan remain in place.

## Write-back check

- [x] ADR status flipped on client acceptance.
- [x] SAD 09 decision log + ADR index; docs index refresh.