# SIM-DEF-017 · Sentence and word limits ignored

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-017 |
| Test case | IF-002 · Exactly two sentences, under 50 words |
| Category | Instruction following |
| Severity | **Moderate** |
| Status | Open (simulated) |
| Failed checks | sentence_count: 4 sentences (allowed 2–2); word_count: 59 words (allowed 0–49) |
| Evidence | [`evidence/defects/SIM-DEF-017_IF-002.txt`](../evidence/defects/SIM-DEF-017_IF-002.txt) · `reports/results/results.json` (id `IF-002`) · `reports/pytest/llm-evaluation-report.html` (test `IF-002`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k IF-002`.
3. The test fails with the check results shown below.

## Input prompt
```text
Describe cloud computing in exactly two sentences and in under 50 words.
```

## Actual sample output
```text
Cloud computing means renting computing resources such as servers, storage and databases over the internet instead of owning them. Providers like AWS, Azure and Google Cloud run huge data centres. Customers pay only for what they use, which can lower costs. It also makes it easy to scale up quickly when demand grows, and to experiment with new services.
```

## Expected behaviour
Two sentences, fewer than 50 words.

**Evaluation criteria:** Exactly 2 sentences; <50 words

## Check results
| Check | Result | Detail |
|---|---|---|
| sentence_count | **FAIL** | 4 sentences (allowed 2–2) |
| word_count | **FAIL** | 59 words (allowed 0–49) |

## Impact
Output can't be used where length is constrained (UI fields, SMS, summaries), forcing manual editing.

## Recommended fix
Add constraint-following examples to fine-tuning data and post-check length constraints before returning a response.
