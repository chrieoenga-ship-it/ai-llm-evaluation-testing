"""Shared fixtures, and the collector that writes machine-readable results after an evaluation run.

When the ``llm_eval`` tests run, every case result is collected and, at the end of the
session, written to ``reports/results/`` (results.json, results.csv, summary.json,
failures.log) using the same writer as ``scripts/run_evaluation.py``.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

import pytest

from llm_eval import __version__
from llm_eval.adapters import build_adapter
from llm_eval.runner import ROOT, fingerprint, load_config, load_dataset, summarise, write_outputs

_COLLECTED: dict[str, dict] = {}
_STARTED = datetime.now(timezone.utc)


@pytest.fixture(scope="session")
def config():
    return load_config(os.environ.get("LLM_EVAL_CONFIG"))


@pytest.fixture(scope="session")
def adapter(config):
    return build_adapter(config, ROOT)


@pytest.fixture(scope="session")
def dataset(config):
    return load_dataset(config)


@pytest.fixture
def record_result():
    def _record(result: dict) -> None:
        _COLLECTED[result["id"]] = result
    return _record


def pytest_sessionfinish(session, exitstatus):
    if not _COLLECTED:
        return
    config = load_config(os.environ.get("LLM_EVAL_CONFIG"))
    order = [c["id"] for c in load_dataset(config)]
    results = [_COLLECTED[i] for i in order if i in _COLLECTED]
    adapter = build_adapter(config, ROOT)
    run = {
        "meta": {"framework_version": __version__, "started_utc": _STARTED.isoformat(timespec="seconds"),
                 "runner": "pytest", "model": adapter.describe(), "dataset": config["run"]["dataset"],
                 "test_cases": len(results), "complete_run": len(results) == len(order),
                 "thresholds": config["thresholds"], "fingerprint": fingerprint(results)},
        "summary": summarise(results, config),
        "results": results,
    }
    out = os.environ.get("LLM_EVAL_RESULTS_DIR") or (ROOT / config["run"]["results_dir"])
    write_outputs(run, out)


# ----------------------------------------------------------------------------- pytest-html presentation
def pytest_html_report_title(report):
    report.title = "AI/LLM Evaluation & Testing Framework · evaluation report"


def pytest_configure(config):
    try:
        from pytest_metadata.plugin import metadata_key
    except ImportError:  # pytest-html not installed
        return
    meta = config.stash[metadata_key]
    for k in [k for k in meta if k not in ("Python", "Platform", "Packages", "Plugins")]:
        meta.pop(k)  # drop machine-specific environment variables
    cfg = load_config(os.environ.get("LLM_EVAL_CONFIG"))
    meta["Model under test"] = (build_adapter(cfg, ROOT).describe().get("model_label")
                                or cfg["run"]["adapter"])
    meta["Nature of results"] = ("Simulated responses (not a real model)" if cfg["run"]["adapter"] == "sample"
                                 else "Live model responses")
