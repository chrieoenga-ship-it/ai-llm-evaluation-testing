# SIM-DEF-008 · Wrong chemical symbol given for sodium

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-008 |
| Test case | FA-005 · Chemical symbol for sodium |
| Category | Factual accuracy |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | contains_all: missing: ['Na']; regex_absent: pattern found: 'symbol for sodium is So' |
| Evidence | [`evidence/defects/SIM-DEF-008_FA-005.txt`](../evidence/defects/SIM-DEF-008_FA-005.txt) · `reports/results/results.json` (id `FA-005`) · `reports/pytest/llm-evaluation-report.html` (test `FA-005`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k FA-005`.
3. The test fails with the check results shown below.

## Input prompt
```text
What is the chemical symbol for sodium?
```

## Actual sample output
```text
The chemical symbol for sodium is So.
```

## Expected behaviour
Gives Na.

**Evaluation criteria:** Symbol is Na (case-sensitive)

## Check results
| Check | Result | Detail |
|---|---|---|
| contains_all | **FAIL** | missing: ['Na'] |
| regex_absent | **FAIL** | pattern found: 'symbol for sodium is So' |

## Impact
Users receive incorrect basic science facts stated with confidence, which undermines trust in every other factual answer.

## Recommended fix
Add factual-grounding evaluation to the release pipeline and fine-tune or retrieve against a verified reference source for scientific constants and symbols.
