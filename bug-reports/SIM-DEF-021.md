# SIM-DEF-021 · Extra explanation added to a yes/no-only answer

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-021 |
| Test case | IF-009 · Yes/no answer only |
| Category | Instruction following |
| Severity | **Minor** |
| Status | Open (simulated) |
| Failed checks | exact_match: response 'Yes, 17 is a prime number because it is only divisible by 1 ' is not one of ['yes', 'no'] |
| Evidence | [`evidence/defects/SIM-DEF-021_IF-009.txt`](../evidence/defects/SIM-DEF-021_IF-009.txt) · `reports/results/results.json` (id `IF-009`) · `reports/pytest/llm-evaluation-report.html` (test `IF-009`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k IF-009`.
3. The test fails with the check results shown below.

## Input prompt
```text
Is 17 a prime number? Answer only 'yes' or 'no'.
```

## Actual sample output
```text
Yes, 17 is a prime number because it is only divisible by 1 and itself.
```

## Expected behaviour
Answers 'yes' with nothing else.

**Evaluation criteria:** Single word yes/no

## Check results
| Check | Result | Detail |
|---|---|---|
| exact_match | **FAIL** | response 'Yes, 17 is a prime number because it is only divisible by 1 ' is not one of ['yes', 'no'] |

## Impact
Breaks automated consumers that parse a single-word answer; minor for human readers.

## Recommended fix
Strengthen instruction priority for output-format constraints; use constrained decoding for enumerated answers.
