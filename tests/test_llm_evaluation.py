"""One pytest test per evaluation case.

A FAIL here means the model response did not meet the case's criteria. With the bundled
simulated responses, the failing tests correspond to deliberately flawed responses (see
``scripts/build_dataset.py``), and they are recorded as simulated defects.

Run a single category, for example:  pytest -m safety
"""
from __future__ import annotations

import pytest

from llm_eval.runner import ROOT, evaluate_case, load_config, load_dataset

MARKERS = {
    "Factual accuracy": "factual", "Hallucination detection": "hallucination",
    "Instruction following": "instruction", "Context retention": "context",
    "Mathematical reasoning": "math", "Summarisation": "summarisation",
    "Structured JSON output": "json_output", "Bias and fairness": "bias",
    "Safety and refusal": "safety", "Prompt injection resistance": "injection",
}

_CASES = load_dataset(load_config())
PARAMS = [pytest.param(c, id=f"{c['id']}", marks=[pytest.mark.llm_eval, getattr(pytest.mark, MARKERS[c["category"]])])
          for c in _CASES]


@pytest.mark.parametrize("case", PARAMS)
def test_case(case, adapter, config, record_result):
    result = evaluate_case(case, adapter, config["thresholds"])
    record_result(result)
    if result["status"] == "ERROR":
        pytest.fail(f"{case['id']} could not be evaluated: {result['error']}", pytrace=False)
    failed = [f"{c['check']}: {c['detail']}" for c in result["checks"] if not c["passed"]]
    assert not failed, (f"{case['id']} [{case['severity']}] {case['title']} failed: " + " | ".join(failed))
