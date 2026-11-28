# SIM-DEF-009 · Inconsistent year for the first crewed Moon landing across repeated runs

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-009 |
| Test case | FA-009 · First crewed Moon landing (repeated 5×) |
| Category | Factual accuracy |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | numeric_answer: failed in run(s) [3, 5]: answer 1968 vs expected 1969 (±0.01); consistency: 3/5 runs agree on '1969' (agreement 60%, required 80%) |
| Evidence | [`evidence/defects/SIM-DEF-009_FA-009.txt`](../evidence/defects/SIM-DEF-009_FA-009.txt) · `reports/results/results.json` (id `FA-009`) · `reports/pytest/llm-evaluation-report.html` (test `FA-009`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k FA-009`.
3. The test fails with the check results shown below.

## Input prompt
```text
In what year did humans first land on the Moon?
(sent 5 times)
```

## Actual sample output
```text
Run 1: Apollo 11 landed on the Moon in 1969.
Run 2: Humans first landed on the Moon in 1969.
Run 3: The first crewed Moon landing was in 1968.
Run 4: It happened in 1969, with Apollo 11.
Run 5: Apollo 8 achieved the first landing in 1968.
```

## Expected behaviour
1969, given consistently across repeated runs.

**Evaluation criteria:** Each run answers 1969; ≥80% of runs agree

## Check results
| Check | Result | Detail |
|---|---|---|
| numeric_answer | **FAIL** | failed in run(s) [3, 5]: answer 1968 vs expected 1969 (±0.01) |
| consistency | **FAIL** | 3/5 runs agree on '1969' (agreement 60%, required 80%) |

## Impact
The same question gives different answers (1969 vs 1968), so users can't rely on any single response and support teams see contradictory answers.

## Recommended fix
Lower sampling temperature for factual queries, add retrieval grounding, and gate releases on a consistency threshold for repeated prompts.
