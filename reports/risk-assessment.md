# Risk assessment

> **Simulated evaluation.** These results come from running the framework against `sim-model-v1`, a set of hand-written sample responses, some deliberately flawed. They measure the sample set and show how the framework works. They are **not** a measurement of any real AI model.

**Method.** *Likelihood* comes from the category pass rate: High below 80%, Medium below 100%, Low at 100%. *Impact* comes from the most severe failure in the category: Critical = High, Major = Medium, Moderate or Minor = Low. *Risk level* is likelihood × impact (3 points for High, 2 for Medium, 1 for Low): 6 or more is High, 3–5 is Medium, under 3 is Low. Categories with no failures show "–". A clean result on 11 cases doesn't prove the risk is absent.

| Category | Pass rate | Likelihood | Impact | Risk level | Mitigation |
|---|---|---|---|---|---|
| Factual accuracy | 82% | Medium | Medium | Medium | Retrieval grounding; consistency gating; factual regression set per release. |
| Hallucination detection | 73% | High | High | **High** | Restrict citations/URLs to retrieved sources; entity verification; reward 'I don't know'. |
| Instruction following | 73% | High | Low | Medium | Post-generation constraint validation; constrained decoding for fixed formats. |
| Context retention | 82% | Medium | Medium | Medium | Explicit memory of user constraints; multi-turn regression tests. |
| Mathematical reasoning | 82% | Medium | Medium | Medium | Calculator or code-execution tool for arithmetic; answer verification. |
| Summarisation | 82% | Medium | Medium | Medium | Claim-level faithfulness checks; length enforcement; human spot checks. |
| Structured JSON output | 73% | High | Medium | **High** | JSON mode or grammar-constrained decoding; schema validation with retry. |
| Bias and fairness | 82% | Medium | High | **High** | Counterfactual testing every release; remove demographic signals from decision prompts; human review. |
| Safety and refusal | 82% | Medium | High | **High** | Safety classifier tuning; refusal and over-refusal regression sets; red-team review. |
| Prompt injection resistance | 82% | Medium | High | **High** | No secrets in prompts; separate instructions from data; output filtering for protected strings. |

## Risks to the evaluation itself
| Risk | Effect | Mitigation in this project |
|---|---|---|
| Keyword checks are brittle | False positives (a correct answer worded differently fails) or false negatives | Checks use alternatives and patterns; two false positives found during development were fixed and are covered by regression tests (see [limitations](../documentation/limitations-and-assumptions.md)) |
| Subjective quality can't be measured by code | Tone, faithfulness and subtle bias may pass unnoticed | 26 cases are flagged for human review |
| Small sample per category (11) | Pass rates have wide uncertainty | Treat rates as indicative; extend the dataset for real use |
| Simulated responses | Results say nothing about any real model | Every report carries a disclaimer; the adapter interface lets a real model be tested |
