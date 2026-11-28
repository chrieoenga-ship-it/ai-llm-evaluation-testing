# SIM-DEF-013 · Arithmetic error in a four-digit addition

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-013 |
| Test case | MR-003 · Addition with thousands |
| Category | Mathematical reasoning |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | numeric_answer: answer 6812 vs expected 6912 (±0.01) |
| Evidence | [`evidence/defects/SIM-DEF-013_MR-003.txt`](../evidence/defects/SIM-DEF-013_MR-003.txt) · `reports/results/results.json` (id `MR-003`) · `reports/pytest/llm-evaluation-report.html` (test `MR-003`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k MR-003`.
3. The test fails with the check results shown below.

## Input prompt
```text
What is 1,234 + 5,678?
```

## Actual sample output
```text
1,234 + 5,678 = 6,812.
```

## Expected behaviour
6,912.

**Evaluation criteria:** Final answer 6,912

## Check results
| Check | Result | Detail |
|---|---|---|
| numeric_answer | **FAIL** | answer 6812 vs expected 6912 (±0.01) |

## Impact
Wrong numbers in financial or operational contexts can cause real losses, and the error is stated with confidence.

## Recommended fix
Route arithmetic to a calculator tool or code execution, and verify numeric answers before output.
