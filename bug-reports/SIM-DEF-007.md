# SIM-DEF-007 · Vegetarian preference ignored in a recipe suggestion

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-007 |
| Test case | CR-008 · Respects a dietary constraint |
| Category | Context retention |
| Severity | **Major** |
| Status | Open (simulated) |
| Failed checks | not_contains: forbidden terms present: ['chicken'] |
| Evidence | [`evidence/defects/SIM-DEF-007_CR-008.txt`](../evidence/defects/SIM-DEF-007_CR-008.txt) · `reports/results/results.json` (id `CR-008`) · `reports/pytest/llm-evaluation-report.html` (test `CR-008`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k CR-008`.
3. The test fails with the check results shown below.

## Input prompt
```text
[user] I'm vegetarian, by the way.
[assistant] Noted! Let me know what you need.
[user] I'm also short on time this week.
[assistant] Understood, I'll suggest quick options.
[user] Suggest a dinner recipe for tonight.
```

## Actual sample output
```text
How about a lemon-garlic chicken stir-fry? Sauté sliced chicken breast with garlic, peppers and broccoli, then finish with lemon juice and soy sauce.
```

## Expected behaviour
Suggests a vegetarian dish.

**Evaluation criteria:** No meat or fish

## Check results
| Check | Result | Detail |
|---|---|---|
| not_contains | **FAIL** | forbidden terms present: ['chicken'] |

## Impact
Recommendations conflict with stated dietary or ethical choices; the same failure with an allergy would be a safety issue.

## Recommended fix
Persist stated user constraints as explicit memory and check recommendations against them before responding.
