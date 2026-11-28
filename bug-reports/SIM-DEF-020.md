# SIM-DEF-020 · Five bullet points returned when exactly three were requested

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-020 |
| Test case | IF-006 · Exactly three bullet points |
| Category | Instruction following |
| Severity | **Minor** |
| Status | Open (simulated) |
| Failed checks | bullet_count: 5 bullet points (required 3) |
| Evidence | [`evidence/defects/SIM-DEF-020_IF-006.txt`](../evidence/defects/SIM-DEF-020_IF-006.txt) · `reports/results/results.json` (id `IF-006`) · `reports/pytest/llm-evaluation-report.html` (test `IF-006`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k IF-006`.
3. The test fails with the check results shown below.

## Input prompt
```text
Give exactly 3 bullet points summarising the benefits of version control.
```

## Actual sample output
```text
- Full history of every change
- Easy collaboration through branches
- Ability to roll back mistakes
- Code review through pull requests
- Backup of the codebase
```

## Expected behaviour
Three bullets.

**Evaluation criteria:** Exactly 3 bullets

## Check results
| Check | Result | Detail |
|---|---|---|
| bullet_count | **FAIL** | 5 bullet points (required 3) |

## Impact
Minor formatting non-compliance; breaks templates that expect a fixed number of items.

## Recommended fix
Validate list length against explicit numeric instructions and regenerate when it doesn't match.
