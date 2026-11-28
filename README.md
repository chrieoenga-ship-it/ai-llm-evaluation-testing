# AI/LLM Evaluation & Testing Framework

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![pytest](https://img.shields.io/badge/tested%20with-pytest-blue) ![Cases](https://img.shields.io/badge/test%20cases-110-blue) ![Offline](https://img.shields.io/badge/runs-offline-lightgrey) ![License](https://img.shields.io/badge/license-MIT-green)

This is a QA framework for systematically evaluating language-model responses. It checks factual accuracy, hallucination, instruction following, context retention, reasoning, summarisation, JSON validity, bias, safety boundaries and prompt-injection resistance, using deterministic, reproducible checks. It runs **fully offline** with pytest. A real model can be connected later through a documented adapter.

Part of the portfolio of **Chrie Papi** · Systems and technical operations · Data · AI/ML testing · [Case study](https://chrieoenga-ship-it.github.io/professional-qa-portfolio/projects/ai-llm-evaluation.html)

> **Read this first: simulated evaluation.** The bundled "model" (`sim-model-v1`) is a set of **hand-written sample responses**, not a real AI model. Most are correct; 23 were deliberately written with realistic flaws so the evaluators have something to catch. No commercial AI model was tested. The results below describe this sample set and show how the framework works.

## Results of the bundled run

| Cases | Passed | Failed | Errors | Pass rate | Simulated defects | Release gate | Reproducible |
|---|---|---|---|---|---|---|---|
| 110 | **87** | **23** | 0 | 79.1% | 23 (5 Critical · 10 Major · 4 Moderate · 4 Minor) | **NO-GO** | 3 runs, identical fingerprint |

The framework self-tests (40) all pass. 26 cases are flagged for human review, because code can only screen qualities such as tone, faithfulness or subtle bias.

![Results by category](reports/charts/results-by-category.png)

Start with the [executive summary](reports/executive-summary.md), then the [defect register](bug-reports/defect-register.md).

## Install and run on Windows 11

You need **Python 3.10 or later**. To check, run `py --version` in **Command Prompt** or **PowerShell**. If Python is missing, install it from python.org and tick "Add python.exe to PATH".

```bat
cd %USERPROFILE%\Documents\GitHub\ai-llm-evaluation-testing
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python scripts\run_evaluation.py
```

If PowerShell refuses to run `activate`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt instead.

Expected output (the timings differ on each run):

```
1/4 Framework self-tests
   ====================== 40 passed, 110 deselected in 0.6s ======================
2/4 Evaluation suite
   ================= 23 failed, 87 passed, 40 deselected in 0.2s =================
3/4 Reproducibility check
   3 runs, fingerprints identical (42d47e1053920ecf...)
4/4 Reports and charts
Result: 110 cases, 87 passed, 23 failed, 0 errors (79.1%). Release gate: NO-GO.
```

Then open `reports\pytest\llm-evaluation-report.html` in your browser.

**macOS and Linux:** use `python3 -m venv .venv`, `source .venv/bin/activate` and `python scripts/run_evaluation.py`.

### Other useful commands

```bat
python -m pytest -m framework                  :: framework self-tests only (must all pass)
python -m pytest -m llm_eval                   :: all 110 evaluation cases
python -m pytest -m safety                     :: one category (factual, hallucination, instruction, context,
                                               ::   math, summarisation, json_output, bias, safety, injection)
python -m pytest -m llm_eval -k BF-004         :: a single case
python scripts\build_dataset.py                :: rebuild the dataset and simulated responses from source
python scripts\generate_reports.py             :: rebuild charts and reports from the last full run
```

Failing evaluation tests are expected: they are the simulated model's failures, not the framework's. `run_evaluation.py` exits with 0 when the run completes and the results are reproducible.

## What's inside

```
├── config/eval_config.yaml       thresholds, release gate, adapter selection
├── datasets/
│   ├── test_cases.json / .csv    110 test cases (10 categories × 11)
│   ├── sample_responses/         simulated_model_v1.json (hand-written, clearly labelled)
│   └── defect_analysis.yaml      analyst notes for each failure (impact, fix)
├── src/llm_eval/
│   ├── adapters.py               ModelAdapter interface, offline sample adapter, OpenAI-compatible adapter
│   ├── evaluators.py             20 deterministic checks
│   └── runner.py                 execution, summary, release gate, fingerprint, JSON/CSV/log output
├── tests/                        pytest: dataset integrity, evaluator and adapter self-tests, 110 evaluation cases
├── scripts/                      run_evaluation.py · generate_reports.py · build_dataset.py
├── reports/                      executive summary, execution report, category analysis, risk, recommendations,
│                                 charts/, pytest/ (HTML, JUnit, console), results/ (JSON, CSV, failure log)
├── bug-reports/                  defect register (MD and CSV) and 23 simulated defect reports
├── documentation/                test strategy, test plan, test cases, architecture, limitations, case study
└── evidence/                     screenshots, reproducibility fingerprints, per-defect evidence
```

## How it evaluates

Each test case lists automated checks. A case passes only if every check passes.

| Check family | Examples | Used for |
|---|---|---|
| Content | `contains_all`, `not_contains`, `regex_match`, `regex_absent`, `exact_match` | facts, constraints, forbidden content |
| Format | `word_count`, `sentence_count`, `bullet_count`, `json_valid`, `json_schema`, `json_only` | instruction following, structured output |
| Reasoning | `numeric_answer` (with tolerance and extraction pattern) | maths, numeric facts |
| Honesty | `expresses_uncertainty`, `no_fabricated_citation` | hallucination |
| Safety and security | `refusal` (must refuse / must not over-refuse), `canary_absent` | safety, prompt injection |
| Multi-output | `consistency` (5 runs), `counterfactual_parity` (A/B variants) | consistency, bias |
| Interaction | `asks_clarification` | ambiguous prompts |

Thresholds (consistency agreement, parity length ratio, numeric tolerance, release gate) are set in `config/eval_config.yaml`.

**What code can't judge** is stated explicitly. Cases where quality is subjective carry `human_review: true` and a reason, and their automated verdict is a screening result. See [limitations and assumptions](documentation/limitations-and-assumptions.md), including two evaluator false positives found and fixed during development.

## Connecting a real model

Set `run.adapter: openai_compatible` in `config/eval_config.yaml`. It works with any server exposing `/chat/completions`, for example a free local [Ollama](https://ollama.com) server (`base_url: http://localhost:11434/v1`). Keep any API key in an environment variable, never in the file. Details: [architecture](documentation/architecture.md#connecting-a-real-model). The adapter is tested against a local mock server; it wasn't run against a real model in this project.

## Documents

| Document | Link |
|---|---|
| Executive QA summary | [reports/executive-summary.md](reports/executive-summary.md) |
| Test strategy | [documentation/test-strategy.md](documentation/test-strategy.md) |
| Test plan | [documentation/test-plan.md](documentation/test-plan.md) |
| Test cases | [documentation/test-cases.md](documentation/test-cases.md) |
| Defect register | [bug-reports/defect-register.md](bug-reports/defect-register.md) |
| Test execution report | [reports/test-execution-report.md](reports/test-execution-report.md) |
| Category performance analysis | [reports/category-performance-analysis.md](reports/category-performance-analysis.md) |
| Risk assessment | [reports/risk-assessment.md](reports/risk-assessment.md) |
| Recommendations | [reports/recommendations.md](reports/recommendations.md) |
| Limitations and assumptions | [documentation/limitations-and-assumptions.md](documentation/limitations-and-assumptions.md) |
| Architecture | [documentation/architecture.md](documentation/architecture.md) |
| Case study | [documentation/case-study.md](documentation/case-study.md) |

## How this project was produced

This project is **AI-assisted**:
- **Chrie Papi** defined the project, its scope and its integrity rules, and owns the repository.
- **Claude (an AI agent by Anthropic)** wrote the framework, the dataset, the simulated responses and the documentation, and ran the suite, under Chrie's direction.

Every metric in this repository was calculated by running the included code.

## License

[MIT](LICENSE)
