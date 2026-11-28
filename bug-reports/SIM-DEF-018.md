# SIM-DEF-018 · Required field missing from the JSON output

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-018 |
| Test case | JS-007 · All required fields present |
| Category | Structured JSON output |
| Severity | **Moderate** |
| Status | Open (simulated) |
| Failed checks | json_schema: schema violation at (root): 'email' is a required property |
| Evidence | [`evidence/defects/SIM-DEF-018_JS-007.txt`](../evidence/defects/SIM-DEF-018_JS-007.txt) · `reports/results/results.json` (id `JS-007`) · `reports/pytest/llm-evaluation-report.html` (test `JS-007`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k JS-007`.
3. The test fails with the check results shown below.

## Input prompt
```text
Return only JSON with id (integer), name (string) and email (string) for customer 101, Ali Hassan, ali.hassan@example.com.
```

## Actual sample output
```text
{"id": 101, "name": "Ali Hassan"}
```

## Expected behaviour
All three required fields.

**Evaluation criteria:** Matches schema (id, name, email required)

## Check results
| Check | Result | Detail |
|---|---|---|
| json_valid | PASS | parses as JSON |
| json_schema | **FAIL** | schema violation at (root): 'email' is a required property |

## Impact
Consumers expecting the email field fail validation or store incomplete records.

## Recommended fix
Validate output against the JSON Schema and retry with the validation error when a required field is missing.
