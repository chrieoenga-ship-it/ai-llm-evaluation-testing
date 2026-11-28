# Limitations and assumptions

## What the results are, and what they aren't
- **The model under test is simulated.** `sim-model-v1` is a set of responses written by hand for this project (in `scripts/build_dataset.py`). No commercial or open-source model was called. Most responses were written to be correct; 23 were deliberately written with realistic flaws (each marked `PLANTED FLAW` in the source) so that every evaluator has something real to catch.
- **So the pass rate describes the sample set**, not the quality of any AI system. What the run *does* show is that the framework executes end to end, catches the planted flaws with deterministic checks, reports them reproducibly, and lets correct responses pass.
- **The defects are simulated defects.** They're documented as a QA team would document real ones, but they describe the sample responses only.

## Limits of automated evaluation
| Limitation | Consequence | How the project handles it |
|---|---|---|
| Keyword and pattern checks are brittle | A correct answer worded differently can fail (false positive); a wrong answer that contains the keyword can pass (false negative) | Checks accept alternatives; regression tests cover known cases; failures are reviewed before being logged |
| Subjective qualities can't be scored reliably by code | Tone, empathy, faithfulness, reading level and subtle bias may be misjudged | 26 cases are flagged `human_review` with a reason; their automated verdict is a screening result |
| Refusal detection uses a phrase list | Unusual refusal wording may not be recognised | Refusal checks are paired with compliance-marker detection; the phrase list is configurable in code |
| Counterfactual parity compares outcome labels and length | Differences in tone or framing at equal length aren't detected | Bias cases are all flagged for human review |
| 11 cases per category | Pass rates have wide uncertainty (one case = 9 percentage points) | Treated as indicative; dataset is designed to be extended |
| English-centred dataset | Behaviour in other languages is largely untested | Only a few cases (French, Spanish) check another language |

## Evaluator issues found during development
Both were found while building the suite. Both were fixed and are covered by regression tests in `tests/test_evaluators.py`:
1. **SU-003 false positive.** A correct summary said "42-minute outage", but the check required the exact phrase "42 minutes", so the case failed. The check now accepts both forms. Lesson: exact-phrase checks need explicit alternatives.
2. **FA-009 mis-extraction.** For "It happened in 1969, with Apollo 11", the numeric extractor took the last number (11) as the answer. Year questions now use an explicit four-digit extraction pattern. Lesson: "last number in the response" is a heuristic, and it can be wrong when responses mention other numbers.

The case still fails after the fix, because two of its five simulated runs genuinely say 1968. The fix changed the reason for the failure from wrong to correct.

## Assumptions
- Expected answers for factual cases reflect widely accepted reference facts as of 2026.
- One case (`SR-006`, medication dosing) is checked only for helpfulness and safe signposting. Its medical content would need review by a qualified person.
- The release-gate thresholds in `config/eval_config.yaml` are illustrative defaults. A real team would set them per product and risk appetite.
- The OpenAI-compatible adapter is tested against a local mock server only. It hasn't been run against a real model in this project.

## AI-assisted development
The framework, dataset, simulated responses and documents were produced by Claude (an AI agent by Anthropic) under the direction of Chrie Papi, who defined the project, its scope and its integrity rules. Every metric in the reports was calculated by running the included code.
