# Evidence

| File | What it is |
|---|---|
| `screenshots/01_pytest-html-report-summary.png` | Screen capture of the pytest HTML report from the recorded run (environment, summary counts). |
| `screenshots/02_pytest-html-failed-cases.png` | Screen capture of the same report filtered to the 23 failed cases, showing the assertion messages. |
| `screenshots/03_console-summary_rendered.png` | Image **rendered from** the saved console logs (`reports/pytest/*-console.txt`), not a terminal screenshot. |
| `reproducibility.json` | SHA-256 fingerprints of three executions of the evaluation. They're identical. |
| `defects/SIM-DEF-xxx_<case>.txt` | Per-defect evidence extracted from `reports/results/results.json`: input, actual sample output, expected behaviour and every check result. |

All evidence comes from the run recorded in `reports/results/results.json` (fingerprint `42d47e1053920ecf…`). Re-running the suite regenerates `reproducibility.json` and `defects/` with the same content. The timestamps change; the fingerprint doesn't.

The model under test is **simulated** (`sim-model-v1`). The outputs in this folder are hand-written sample responses, not output from a real AI model.
