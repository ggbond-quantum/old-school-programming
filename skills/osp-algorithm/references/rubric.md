# Algorithm Review Rubric — 10 Dimensions

Use with `../SKILL.md`. Dimension names follow `docs/intent/algorithm.md`;
render them in the client's language.

| # | Dimension | Core question | Evidence to look for | Typical defects | Suggestion pattern |
|---|---|---|---|---|---|
| 1 | Correctness and effectiveness（正确性与有效性） | Does it solve the stated problem within the constraints? | Input/output, invariants, termination, edge cases | Missing termination; wrong base case; unstated input assumption | Add the invariant or guard; state the assumption; fix the base case |
| 2 | Time complexity and runtime efficiency（时间复杂度） | How fast is it; is the growth acceptable? | Loops, recursion, dominant operation, input parameter | Hidden nested scan; repeated work; wrong complexity claim | Derive the complexity; hoist or cache the repeated work |
| 3 | Space and resource consumption（空间与资源） | How much memory, bandwidth, or energy does it need? | Auxiliary structures, recursion depth, copies | Unbounded cache; avoidable copy; deep recursion | Bound the structure; stream instead of copy; convert to iteration |
| 4 | Stability and robustness（稳定性与鲁棒性） | Does it tolerate noise, outliers, distribution change? | Guards, fallbacks, thresholds, failure paths | No guard on empty or extreme input; brittle threshold | Add the guard; state the operating range; add the fallback |
| 5 | Scalability and parallelism（可扩展性与并行性） | Can it grow with data and nodes? | Partitioning, independent work, synchronization | Global state; sequential bottleneck; unbounded fan-out | Partition the work; remove the shared state; bound the fan-out |
| 6 | Interpretability and controllability（可解释性与可控性） | Can the result be explained, audited, tuned? | Intermediate outputs, parameters, deterministic steps | Opaque step; hidden parameter; non-reproducible ordering | Expose the intermediate value; name the parameter; fix the ordering |
| 7 | Fairness, safety, and privacy（公平性、安全与隐私） | Is it fair, safe, compliant for the stated use? | Sensitive inputs, group impact, data retention | Sensitive attribute used without need; no retention rule | Remove the unnecessary attribute; state the retention and access rule |
| 8 | Engineering implementation and maintenance cost（工程与维护成本） | Is it easy to implement, deploy, maintain? | Data structures, dependencies, special cases | Clever trick with no explanation; too many special cases | Replace the trick with a named pattern; merge special cases |
| 9 | Data and training cost（数据与训练成本） | How much data and compute does it depend on? | Data volume, labeling, retraining, GPU needs | Undisclosed data dependency; expensive retraining | State the data requirement; add an incremental update path |
| 10 | Experiment evaluation rigor（实验评估规范性，meta） | Is the comparison fair and the conclusion credible? | Baseline, metric, split, seeds, stopping rule | No baseline; metric mismatch; cherry-picked run | Name the baseline and metric; pre-register the protocol; report all runs |

## Status and evidence discipline

- `evidenced`: the pseudocode shows enough to judge.
- `not shown`: relevant but absent; usually suggest "add it".
- `needs input`: judgment depends on the problem, data, or metric.
- `not applicable`: out of scope for this algorithm.

Rules: cite a step or line, not an impression; mark every assumption — a
conditional judgment is not a defect; dimension 10 judges the client's
evidence claims, never the pseudocode's style; prefer three to five
high-impact issues over many minor gaps.

## Correctness checklist

- Invariant: what stays true before and after each loop or recursive call?
- Termination: what strictly decreases or bounds the recursion?
- Edge cases: empty, single element, duplicates, negative/zero, overflow.
- Failure path: what happens on invalid input or resources?

## Complexity checklist

- Name the input parameter driving growth (`n`, `m`, `V`, `E`, ...).
- Identify the dominant operation; count its executions.
- Give the worst case; average/best only when the pseudocode makes it
  defensible; state any data-shape assumption behind the derivation.

## Priority rule

Rank issues: (1) correctness or termination defect; (2) complexity claim
mismatching the pseudocode; (3) missing guard on a realistic edge case;
(4) readability, naming, or maintenance gap. The first three to five become
"Top issues".