# Architecture

```
            config/eval_config.yaml          datasets/test_cases.json
            (thresholds, adapter, gate)      (110 cases + checks)
                        │                              │
                        ▼                              ▼
 ┌──────────────────────────────── src/llm_eval ────────────────────────────────┐
 │  adapters.py                 runner.py                    evaluators.py      │
 │  ModelAdapter (interface)    build messages ──► adapter   18 single checks   │
 │   ├ SampleResponseAdapter    apply checks ◄───────────────  consistency      │
 │   └ OpenAICompatibleAdapter  summarise + release gate      counterfactual    │
 │                              fingerprint (SHA-256)          parity           │
 └──────────────────────────────────────────┬───────────────────────────────────┘
                                            │
                tests/ (pytest)             ▼
                 ├ test_dataset_integrity ┐  framework self-tests (-m framework)
                 ├ test_evaluators        │
                 ├ test_adapters          ┘
                 └ test_llm_evaluation       one test per case (-m llm_eval) ──► conftest collector
                                                                              │
                     reports/results/results.json · results.csv · summary.json · failures.log
                     reports/pytest/llm-evaluation-report.html · *-junit.xml
                                                                              │
                     scripts/generate_reports.py ◄──── datasets/defect_analysis.yaml
                         │
                         ├ reports/charts/*.png
                         ├ reports/*.md  (executive summary, execution, category analysis, risk, recommendations)
                         ├ bug-reports/  (defect register + one file per defect)
                         └ evidence/defects/
```

## Components
| Component | Responsibility |
|---|---|
| `adapters.py` | The only place that talks to a model. `generate(case_id, messages, sample_index, variant)` returns text. |
| `evaluators.py` | Pure functions `(output, params, thresholds) → CheckResult`. No network, no randomness. |
| `runner.py` | Builds chat messages (system + history + prompt), calls the adapter (once, *n* times, or per variant), applies the checks, summarises, writes outputs. |
| `tests/conftest.py` | Collects each case result during pytest and writes the JSON/CSV/log files at the end of the session. |
| `scripts/run_evaluation.py` | One command: self-tests, then the evaluation, the reproducibility check and the reports. |
| `scripts/generate_reports.py` | Turns recorded results into charts and documents; refuses to run if the defect notes don't match the actual failures. |
| `scripts/build_dataset.py` | Source of the dataset and the simulated responses (with every planted flaw marked). |

## Connecting a real model
1. Start a local model server that speaks the OpenAI chat-completions format (for example `ollama serve` with `ollama pull llama3.1`), or use a hosted API that follows the same format.
2. In `config/eval_config.yaml` set `run.adapter: openai_compatible`, and set `base_url` and `model`. If a key is needed, put it in an environment variable (`set LLM_API_KEY=...` on Windows) and never in the file.
3. Run `python scripts/run_evaluation.py`. The `repeat` cases call the model 5 times; the `pair` cases call it once per variant.
4. Re-label the reports before sharing them: the bundled defect notes describe the simulated responses and would need rewriting for a real model. The report generator stops if notes and failures don't match, so new notes are required anyway.

To support a different API, subclass `ModelAdapter`, implement `generate`, and register it in `build_adapter`.
