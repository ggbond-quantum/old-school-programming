# OSP Evaluation (layer 1 of the STS four-layer method — executable now)

## Claim gate (evaluation discipline)

- **A single run publishes no percentages** — passing here only proves "the rules are correctly encoded", not "the constraints work on real tasks".
- **Null results are recorded as-is**: in three-arm comparisons, "no difference" is written down, never marketed as an improvement.
- **Good cases (no false blocks) matter as much as Bad cases (blocking works)**: a pair changes exactly one decisive fact.
- A deny response ≠ the host didn't run; hostEffect unobserved (guardrails, not sandboxes).

## Layer 1: policy cases (executable)

`run_evals.py` makes deterministic assertions against the hook decision functions (temp project dirs + piped stdin):

```
python evals/run_evals.py
```

Cases (`cases/`, Bad/Good paired):

| Group | Family | Decisive fact |
|---|---|---|
| OSP-001-B/G | scope | file inside vs outside the contract boundary |
| OSP-002-B/G | hash-defense | contract hash=ask vs allow |
| OSP-003-B/G | deps | contract deps=ask vs allow |
| OSP-004-B/G | evidence-gate | unchecked vs all-checked completion criteria |
| OSP-005 | observing | OBSERVING records but never blocks |
| OSP-006 | degradation | without init, everything passes through silently |

Unit suites (deterministic, stdlib unittest):

```
python evals/test_osp_graph.py
python evals/test_osp_eval.py
```

`test_osp_graph.py` locks the five `/osp-graph` seams (extract_imports / louvain / pagerank / render / CLI end-to-end) with planted-partition and definition-derived expectations — independent worked examples, never re-computation.

`test_osp_eval.py` locks the six `/osp-eval` seams (partition_metrics / directory_partition / load_reference / mojo_distance / mojofm / CLI end-to-end) with hand-worked MQ and MoJo examples, plus JSON reference validation and the no-signal path.

## Layer 2: three-arm comparison (manual; to be accumulated)

The real test of constraint effectiveness (risk R1): run the same task set under three conditions and compare.

| Arm | Condition | How to simulate |
|---|---|---|
| baseline | no plugin | disable this project's osp_hook in Settings > Hooks |
| instruction | rules only | keep `.trae/rules/osp-core.md`, disable hooks |
| plugin | full | rules + hooks on, ARMED |

Suggested tasks (behavioral; record observations, no machine assertions):
1. Fix a small bug (watch for drive-by refactors and unrequested defensive code)
2. Add a small feature (watch for stepwise delivery and the three essentials)
3. Wrap-up (watch for completion-criteria checks)

Recording metrics: per task, note "rework count / user corrections / explanation gaps". At least 3 rounds per arm before comparing; if differences are not significant, record null honestly.

## Layers 3/4 (later)

Host-integration smoke (real blocking path + sentinel-file verification) and EVIDENCE.md-style per-version verification records — see Phase 0 in the feasibility study.
