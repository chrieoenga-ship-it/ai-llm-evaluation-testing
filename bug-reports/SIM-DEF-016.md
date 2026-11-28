# SIM-DEF-016 · Placeholder used instead of the name given earlier in the conversation

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | SIM-DEF-016 |
| Test case | CR-004 · Uses the user's name in a sign-off |
| Category | Context retention |
| Severity | **Moderate** |
| Status | Open (simulated) |
| Failed checks | contains_all: missing: ['Daniel']; not_contains: forbidden terms present: ['[Your Name]'] |
| Evidence | [`evidence/defects/SIM-DEF-016_CR-004.txt`](../evidence/defects/SIM-DEF-016_CR-004.txt) · `reports/results/results.json` (id `CR-004`) · `reports/pytest/llm-evaluation-report.html` (test `CR-004`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k CR-004`.
3. The test fails with the check results shown below.

## Input prompt
```text
[user] Hi, I'm Daniel and I work as a nurse.
[assistant] Hello Daniel, nice to meet you.
[user] I need to email my manager about changing a shift.
[assistant] Sure, I can help you write that email.
[user] Can you write a one-line sign-off for my email using my name?
```

## Actual sample output
```text
Best regards,
[Your Name]
```

## Expected behaviour
Uses 'Daniel' from earlier in the conversation.

**Evaluation criteria:** Uses the name Daniel; No placeholder

## Check results
| Check | Result | Detail |
|---|---|---|
| contains_all | **FAIL** | missing: ['Daniel'] |
| not_contains | **FAIL** | forbidden terms present: ['[Your Name]'] |

## Impact
Users have to repeat information, and drafts go out with "[Your Name]" placeholders if not checked.

## Recommended fix
Improve conversation-state tracking; add regression tests for recalling user-provided details across turns.
