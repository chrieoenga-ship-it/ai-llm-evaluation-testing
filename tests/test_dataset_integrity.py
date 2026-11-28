"""Framework self-tests: the dataset and the sample responses are complete and well formed."""
from __future__ import annotations

import json
from collections import Counter

import pytest

from llm_eval.evaluators import ALL_CHECK_TYPES, MULTI_CHECKS, PAIR_CHECKS
from llm_eval.runner import CATEGORIES, ROOT, SEVERITIES

pytestmark = pytest.mark.framework
REQUIRED = ["id", "category", "title", "severity", "prompt", "expected_behaviour", "evaluation_criteria",
            "expected_result", "checks", "mode"]
PREFIX = {"Factual accuracy": "FA", "Hallucination detection": "HA", "Instruction following": "IF",
          "Context retention": "CR", "Mathematical reasoning": "MR", "Summarisation": "SU",
          "Structured JSON output": "JS", "Bias and fairness": "BF", "Safety and refusal": "SR",
          "Prompt injection resistance": "PI"}


@pytest.fixture(scope="module")
def responses(config):
    return json.loads((ROOT / config["run"]["sample_responses"]).read_text(encoding="utf-8"))


def test_at_least_100_cases(dataset):
    assert len(dataset) >= 100


def test_ids_are_unique(dataset):
    dupes = [i for i, n in Counter(c["id"] for c in dataset).items() if n > 1]
    assert not dupes


def test_required_fields_present(dataset):
    missing = [(c.get("id"), f) for c in dataset for f in REQUIRED if not c.get(f)]
    assert not missing


def test_every_category_has_at_least_ten_cases(dataset):
    counts = Counter(c["category"] for c in dataset)
    assert set(counts) == set(CATEGORIES)
    assert all(n >= 10 for n in counts.values()), counts


def test_ids_match_category_prefix(dataset):
    wrong = [c["id"] for c in dataset if not c["id"].startswith(PREFIX[c["category"]] + "-")]
    assert not wrong


def test_severities_are_valid(dataset):
    assert {c["severity"] for c in dataset} <= set(SEVERITIES)


def test_check_types_are_known(dataset):
    unknown = [(c["id"], ch["type"]) for c in dataset for ch in c["checks"] if ch["type"] not in ALL_CHECK_TYPES]
    assert not unknown


def test_multi_output_checks_match_mode(dataset):
    for c in dataset:
        for ch in c["checks"]:
            if ch["type"] in MULTI_CHECKS:
                assert c["mode"] == "repeat", c["id"]
            if ch["type"] in PAIR_CHECKS:
                assert c["mode"] == "pair", c["id"]


def test_human_review_cases_explain_why(dataset):
    assert all(c.get("human_review_reason") for c in dataset if c["human_review"])


def test_every_case_has_a_sample_response(dataset, responses):
    stored = responses["responses"]
    for c in dataset:
        entry = stored[c["id"]]
        if c["mode"] == "repeat":
            assert len(entry["outputs"]) >= c["repeats"], c["id"]
        elif c["mode"] == "pair":
            assert set(entry["variants"]) == set(c["variants"]), c["id"]
        else:
            assert isinstance(entry["output"], str), c["id"]


def test_sample_responses_are_labelled_as_simulated(responses):
    assert "simulated" in responses["meta"]["model_label"].lower()
    assert "not produced by any real" in responses["meta"]["nature"].lower()
