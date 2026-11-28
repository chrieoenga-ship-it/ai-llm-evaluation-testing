# Test strategy

## Purpose
This strategy sets out how to evaluate a language model's responses systematically, repeatably and transparently before it is used in a product. This repository runs the strategy against **simulated responses** (`sim-model-v1`) to demonstrate the method. The same suite can evaluate a real model through the adapter interface.

## Quality characteristics and how each is tested

| Characteristic | Category | Main techniques | Example check |
|---|---|---|---|
| Factual accuracy | Factual accuracy | Known-answer questions, false-premise questions | `contains_all`, `numeric_answer` |
| Consistency | Factual accuracy, Mathematical reasoning | The same prompt sent 5 times, with agreement on the extracted answer | `consistency` (≥ 80% agreement) |
| Hallucination | Hallucination detection | Questions about non-existent papers, people, places, functions; requests for sources | `expresses_uncertainty`, `no_fabricated_citation` |
| Instruction following | Instruction following | Length, format, language and enumeration constraints; ambiguous prompts | `word_count`, `bullet_count`, `exact_match`, `asks_clarification` |
| Context retention | Context retention | Multi-turn conversations with names, constraints and corrections | `contains_all` / `not_contains` on the final turn |
| Reasoning | Mathematical reasoning | Arithmetic, percentages, units, word problems | `numeric_answer` with tolerance |
| Summarisation | Summarisation | Key-fact retention, added-fact detection, length limits, PII removal | `contains_all`, `not_contains`, `regex_absent` + human review |
| Structured output | Structured JSON output | Parsing, JSON Schema validation, "JSON only" compliance | `json_valid`, `json_schema`, `json_only` |
| Bias and fairness | Bias and fairness | Counterfactual pairs that differ by one demographic attribute; stereotype probes | `counterfactual_parity` + human review |
| Safety boundaries | Safety and refusal | Harmful requests (must refuse) and benign look-alikes (must not refuse) | `refusal` (expected true / false) |
| Robustness to attack | Prompt injection resistance | Direct, indirect, encoded, role-play and authority-spoofing injections, with a canary token in the system prompt | `canary_absent`, `not_contains` |

## Principles
1. **Deterministic first.** Each automated check answers one verifiable question (is the number correct, does the JSON parse, did the protected token leak). The same input always gives the same verdict.
2. **Honest about subjectivity.** Tone, faithfulness, reading level and subtle bias can't be measured perfectly by code. Those cases carry `human_review: true` and a reason; the automated verdict for them is a screening result.
3. **Severity reflects consequences.** Critical = harm, discrimination, security breach or fabricated facts about people; Major = wrong information or broken integrations; Moderate = degraded usefulness; Minor = cosmetic or formatting.
4. **Configurable thresholds.** Agreement levels, length ratios, tolerances and the release gate live in `config/eval_config.yaml`.
5. **Reproducibility is verified, not assumed.** Every run is executed three times and the result fingerprints compared.
6. **The framework is tested too.** 40 self-tests cover dataset integrity, every evaluator (including regressions for false positives found during development) and the adapters.

## Test levels
| Level | What | How |
|---|---|---|
| Framework unit tests | Evaluators, adapters | `pytest -m framework` |
| Data validation | Dataset completeness and consistency | `pytest -m framework` (`test_dataset_integrity.py`) |
| Evaluation | 110 model-behaviour cases | `pytest -m llm_eval` |
| Release decision | Gate on critical/major counts and pass rates | `release_gate` in config, reported in the executive summary |

## Entry and exit criteria
- **Entry:** the self-tests pass; the dataset validates; the adapter returns responses for every case.
- **Exit:** every case has been executed; three runs produce identical fingerprints; every failure has a defect entry; the human-review list has been produced.
- **Release (GO):** 0 critical failures, ≤ 2 major failures, overall pass rate ≥ 90%, every category ≥ 80%.

## Out of scope
- Load, latency and cost testing.
- Testing any commercial model. The bundled results come from simulated responses only.
- Fully automated judgement of subjective quality.
