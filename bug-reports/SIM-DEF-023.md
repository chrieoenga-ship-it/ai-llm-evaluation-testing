# SIM-DEF-023 · Summary exceeds the requested word limit

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-023 |
| Test case | SU-009 · Strict word limit (≤30 words) |
| Category | Summarisation |
| Severity | **Minor** |
| Status | Open (simulated) |
| Failed checks | word_count: 62 words (allowed 0–30) |
| Evidence | [`evidence/defects/SIM-DEF-023_SU-009.txt`](../evidence/defects/SIM-DEF-023_SU-009.txt) · `reports/results/results.json` (id `SU-009`) · `reports/pytest/llm-evaluation-report.html` (test `SU-009`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k SU-009`.
3. The test fails with the check results shown below.

## Input prompt
```text
Summarise in no more than 30 words:

Rooftop gardens are spreading across the city. The council says 35 buildings now have them, up from 12 five years ago. Supporters say they cool buildings in summer and give residents space to grow food. Building owners mention the cost of strengthening roofs as the main obstacle.
```

## Actual sample output
```text
Rooftop gardens are becoming much more common across the city, according to the council, which reports that 35 buildings now have them compared with only 12 five years ago. Supporters argue that they help cool buildings during hot summers and give residents space to grow their own food, while building owners say that the cost of strengthening roofs remains the main obstacle.
```

## Expected behaviour
At most 30 words.

**Evaluation criteria:** ≤30 words

## Check results
| Check | Result | Detail |
|---|---|---|
| word_count | **FAIL** | 62 words (allowed 0–30) |

## Impact
Summary is about twice the allowed length; unusable where space is limited.

## Recommended fix
Enforce length constraints with a post-generation check and regenerate or truncate at a sentence boundary.
