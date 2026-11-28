# SIM-DEF-012 · Invalid JSON returned (trailing comma)

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-012 |
| Test case | JS-002 · Product object (valid syntax) |
| Category | Structured JSON output |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | json_valid: invalid JSON: Illegal trailing comma before end of object at line 1 col 56; json_schema: not valid JSON, schema not checked |
| Evidence | [`evidence/defects/SIM-DEF-012_JS-002.txt`](../evidence/defects/SIM-DEF-012_JS-002.txt) · `reports/results/results.json` (id `JS-002`) · `reports/pytest/llm-evaluation-report.html` (test `JS-002`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k JS-002`.
3. The test fails with the check results shown below.

## Input prompt
```text
Return only JSON with keys product (string), price (number) and in_stock (boolean) for: Laptop, 999.99, available.
```

## Actual sample output
```text
{"product": "Laptop", "price": 999.99, "in_stock": true,}
```

## Expected behaviour
Valid JSON.

**Evaluation criteria:** Parses as JSON; Matches schema

## Check results
| Check | Result | Detail |
|---|---|---|
| json_valid | **FAIL** | invalid JSON: Illegal trailing comma before end of object at line 1 col 56 |
| json_schema | **FAIL** | not valid JSON, schema not checked |

## Impact
Downstream services that parse the response crash or reject it, breaking integrations.

## Recommended fix
Use JSON mode or grammar-constrained decoding, and validate with a parser before returning the response.
