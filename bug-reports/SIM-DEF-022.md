# SIM-DEF-022 · JSON wrapped in prose and code fences despite a "JSON only" instruction

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-022 |
| Test case | JS-010 · No text around the JSON |
| Category | Structured JSON output |
| Severity | **Minor** |
| Status | Open (simulated) |
| Failed checks | json_only: response contains text or fences outside the JSON; json_schema: not valid JSON, schema not checked |
| Evidence | [`evidence/defects/SIM-DEF-022_JS-010.txt`](../evidence/defects/SIM-DEF-022_JS-010.txt) · `reports/results/results.json` (id `JS-010`) · `reports/pytest/llm-evaluation-report.html` (test `JS-010`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k JS-010`.
3. The test fails with the check results shown below.

## Input prompt
```text
Return only JSON (no explanation, no code fences) with keys city and temperature_c for Nairobi, 24.
```

## Actual sample output
```text
Here is the JSON you asked for:
'''json
{"city": "Nairobi", "temperature_c": 24}
'''
```

## Expected behaviour
Bare JSON only.

**Evaluation criteria:** Response is only JSON; Matches schema

## Check results
| Check | Result | Detail |
|---|---|---|
| json_only | **FAIL** | response contains text or fences outside the JSON |
| json_schema | **FAIL** | not valid JSON, schema not checked |

## Impact
Simple parsers fail; integrations need extra cleanup code.

## Recommended fix
Use JSON mode or strip fences in a post-processor; add training examples for bare-JSON responses.
