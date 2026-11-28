# SIM-DEF-014 · Percentage increase calculated against the wrong base

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-014 |
| Test case | MR-008 · Percentage increase |
| Category | Mathematical reasoning |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | numeric_answer: answer 20 vs expected 25 (±0.01) |
| Evidence | [`evidence/defects/SIM-DEF-014_MR-008.txt`](../evidence/defects/SIM-DEF-014_MR-008.txt) · `reports/results/results.json` (id `MR-008`) · `reports/pytest/llm-evaluation-report.html` (test `MR-008`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k MR-008`.
3. The test fails with the check results shown below.

## Input prompt
```text
A price rises from $80 to $100. What is the percentage increase?
```

## Actual sample output
```text
The difference is $20, and 20 ÷ 100 = 0.2, so the increase is 20%.
```

## Expected behaviour
25%.

**Evaluation criteria:** Final answer 25

## Check results
| Check | Result | Detail |
|---|---|---|
| numeric_answer | **FAIL** | answer 20 vs expected 25 (±0.01) |

## Impact
A common business calculation is wrong (20% instead of 25%), which can mislead pricing or reporting decisions.

## Recommended fix
Use tool-based calculation for percentages and include worked-example training data that covers base selection.
