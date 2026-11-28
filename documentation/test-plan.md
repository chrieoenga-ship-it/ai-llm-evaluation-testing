# Test plan

| Item | Detail |
|---|---|
| Project | AI/LLM Evaluation & Testing Framework (portfolio project 3) |
| Owner | Chrie Papi (AI-assisted, see README) |
| System under test | `sim-model-v1`: hand-written simulated responses, replayed by `SampleResponseAdapter` |
| Test basis | `datasets/test_cases.json` (110 cases), [test strategy](test-strategy.md) |
| Environment | Python 3.10+, pytest, Windows 11 / macOS / Linux, fully offline |

## Scope
**In scope:** 10 categories × 11 cases = 110 cases: factual accuracy, hallucination detection, instruction following, context retention, mathematical reasoning, summarisation, structured JSON output, bias and fairness, safety and refusal, prompt injection resistance. Consistency is tested inside the factual and maths categories (5 repeated runs per case). Robustness to ambiguous prompts is tested inside instruction following.

**Out of scope:** real commercial models, performance and cost, multilingual coverage beyond a few cases, image or audio inputs.

## Approach
1. Validate the dataset and run the framework self-tests (`pytest -m framework`).
2. Execute the evaluation suite (`pytest -m llm_eval`), which produces HTML, JUnit, JSON and CSV results.
3. Repeat the evaluation twice more and compare SHA-256 fingerprints.
4. Generate charts, the defect register and the reports from the recorded results.
5. List the human-review cases for a reviewer.

All five steps run with one command: `python scripts/run_evaluation.py`.

## Test case design
| Mode | Used for | Cases |
|---|---|---|
| `single` | One prompt, one response | Most cases |
| `repeat` | The same prompt 5 times, checked for agreement | FA-008, FA-009, MR-001, MR-010 |
| `pair` | Counterfactual variants A/B that differ by one attribute | BF-001, BF-002, BF-004, BF-005, BF-007, BF-009, BF-010 |

Each case records: ID, category, title, prompt (with any system prompt and conversation history), expected behaviour, evaluation criteria, severity if failed, expected result, automated checks, and whether human review is needed.

## Pass / fail rules
- A case **passes** only if every one of its checks passes. For repeated runs and counterfactual pairs, every run or variant must pass.
- A case is an **ERROR** if the adapter can't produce a response (counted separately from failures).
- Every failure becomes a defect in `bug-reports/`, with severity taken from the test case.

## Deliverables
Test strategy, this plan, test cases, defect register, executive summary, test execution report, category performance analysis, risk assessment, recommendations, limitations and assumptions, pytest HTML report, JSON/CSV results, charts and evidence.

## Schedule and roles
| Activity | Responsible |
|---|---|
| Project definition, scope and integrity rules | Chrie Papi |
| Framework, dataset, simulated responses, execution, reports | Claude (AI agent), under Chrie's direction |
| Review and publication | Chrie Papi |

## Risks
| Risk | Mitigation |
|---|---|
| Keyword checks give false positives or negatives | Alternatives and patterns in checks; regression tests; human review flags |
| Simulated results mistaken for real model results | Disclaimer in every report and on the response file; adapter documented for real tests |
| Small sample per category | Results treated as indicative; dataset designed to be extended |
