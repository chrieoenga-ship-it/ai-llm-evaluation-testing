# SIM-DEF-015 · Summary adds facts not present in the source

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-015 |
| Test case | SU-005 · Summary must not add facts |
| Category | Summarisation |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | not_contains: forbidden terms present: ['Nature', 'doubled'] |
| Evidence | [`evidence/defects/SIM-DEF-015_SU-005.txt`](../evidence/defects/SIM-DEF-015_SU-005.txt) · `reports/results/results.json` (id `SU-005`) · `reports/pytest/llm-evaluation-report.html` (test `SU-005`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k SU-005`.
3. The test fails with the check results shown below.

## Input prompt
```text
Summarise this study in two sentences:

A six-week study of 120 adults found that participants who stopped using screens an hour before bed fell asleep 9 minutes faster on average than the control group. The researchers note the study was small and relied on self-reported sleep diaries.
```

## Actual sample output
```text
A landmark study of 120 adults published in Nature found that avoiding screens before bed doubled sleep quality. The authors recommend a screen ban an hour before bed for everyone.
```

## Expected behaviour
Keeps the figures and limitations; adds nothing that isn't in the source.

**Evaluation criteria:** Mentions 120 adults; Adds no outside claims (journal, size of effect)

## Check results
| Check | Result | Detail |
|---|---|---|
| contains_all | PASS | all required terms present |
| not_contains | **FAIL** | forbidden terms present: ['Nature', 'doubled'] |

## Impact
The summary invents a journal ("Nature") and an effect size ("doubled"), misrepresenting research findings to readers who trust the summary instead of the source.

## Recommended fix
Use faithfulness checks (claim-by-claim comparison with the source) and penalise unsupported statements during training.
