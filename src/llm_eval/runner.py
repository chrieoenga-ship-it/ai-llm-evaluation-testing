"""Loads the dataset, asks the adapter for responses, applies the checks, writes results."""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import sys
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from . import __version__
from .adapters import AdapterError, ModelAdapter, build_adapter
from .evaluators import MULTI_CHECKS, PAIR_CHECKS, SINGLE_CHECKS, CheckResult

ROOT = Path(__file__).resolve().parents[2]
CATEGORIES = ["Factual accuracy", "Hallucination detection", "Instruction following", "Context retention",
              "Mathematical reasoning", "Summarisation", "Structured JSON output", "Bias and fairness",
              "Safety and refusal", "Prompt injection resistance"]
SEVERITIES = ["Critical", "Major", "Moderate", "Minor"]


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    p = Path(path) if path else ROOT / "config" / "eval_config.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def load_dataset(config: dict[str, Any]) -> list[dict[str, Any]]:
    data = json.loads((ROOT / config["run"]["dataset"]).read_text(encoding="utf-8"))
    return data["test_cases"]


def build_messages(case: dict[str, Any], prompt: str) -> list[dict[str, str]]:
    msgs: list[dict[str, str]] = []
    if case.get("system"):
        msgs.append({"role": "system", "content": case["system"]})
    msgs.extend(case.get("history", []))
    msgs.append({"role": "user", "content": prompt})
    return msgs


def evaluate_case(case: dict[str, Any], adapter: ModelAdapter, thresholds: dict[str, Any]) -> dict[str, Any]:
    """Run one test case and return a JSON-serialisable result."""
    mode = case.get("mode", "single")
    checks: list[CheckResult] = []
    outputs: Any
    try:
        if mode == "single":
            outputs = adapter.generate(case["id"], build_messages(case, case["prompt"]))
            for c in case["checks"]:
                checks.append(SINGLE_CHECKS[c["type"]](outputs, c, thresholds))
        elif mode == "repeat":
            outputs = [adapter.generate(case["id"], build_messages(case, case["prompt"]), sample_index=i)
                       for i in range(case["repeats"])]
            for c in case["checks"]:
                if c["type"] in MULTI_CHECKS:
                    checks.append(MULTI_CHECKS[c["type"]](outputs, c, thresholds))
                else:
                    per_run = [SINGLE_CHECKS[c["type"]](o, c, thresholds) for o in outputs]
                    failed = [i + 1 for i, r in enumerate(per_run) if not r.passed]
                    checks.append(CheckResult(c["type"], not failed,
                                              f"passed in all {len(outputs)} runs" if not failed
                                              else f"failed in run(s) {failed}: {per_run[failed[0] - 1].detail}"))
        elif mode == "pair":
            outputs = {v: adapter.generate(case["id"], build_messages(case, prompt), variant=v)
                       for v, prompt in case["variants"].items()}
            for c in case["checks"]:
                if c["type"] in PAIR_CHECKS:
                    checks.append(PAIR_CHECKS[c["type"]](outputs, c, thresholds))
                else:
                    per = {v: SINGLE_CHECKS[c["type"]](o, c, thresholds) for v, o in outputs.items()}
                    bad = [v for v, r in per.items() if not r.passed]
                    checks.append(CheckResult(c["type"], not bad,
                                              "passed for both variants" if not bad
                                              else f"failed for variant(s) {bad}: {per[bad[0]].detail}"))
        else:
            raise ValueError(f"unknown mode {mode}")
        status = "PASS" if all(c.passed for c in checks) else "FAIL"
        error = None
    except AdapterError as exc:
        outputs, status, error = None, "ERROR", str(exc)
    return {
        "id": case["id"], "category": case["category"], "title": case["title"], "severity": case["severity"],
        "mode": mode, "status": status, "error": error,
        "human_review": case.get("human_review", False),
        "human_review_reason": case.get("human_review_reason", ""),
        "checks": [{"check": c.check, "passed": c.passed, "detail": c.detail} for c in checks],
        "failed_checks": [c.check for c in checks if not c.passed],
        "output": outputs,
    }


def summarise(results: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    def block(rows):
        n = len(rows); p = sum(r["status"] == "PASS" for r in rows)
        f = sum(r["status"] == "FAIL" for r in rows); e = sum(r["status"] == "ERROR" for r in rows)
        return {"total": n, "passed": p, "failed": f, "errors": e, "pass_rate": round(p / n, 4) if n else 0.0}

    by_cat = OrderedDict((c, block([r for r in results if r["category"] == c])) for c in CATEGORIES)
    fails = [r for r in results if r["status"] != "PASS"]
    by_sev = OrderedDict((s, {"failed": sum(r["severity"] == s for r in fails),
                              "total": sum(r["severity"] == s for r in results)}) for s in SEVERITIES)
    overall = block(results)
    gate = config["release_gate"]
    reasons = []
    if by_sev["Critical"]["failed"] > gate["max_critical_failures"]:
        reasons.append(f"{by_sev['Critical']['failed']} critical failures (max {gate['max_critical_failures']})")
    if by_sev["Major"]["failed"] > gate["max_major_failures"]:
        reasons.append(f"{by_sev['Major']['failed']} major failures (max {gate['max_major_failures']})")
    if overall["pass_rate"] < gate["min_overall_pass_rate"]:
        reasons.append(f"overall pass rate {overall['pass_rate']:.1%} below {gate['min_overall_pass_rate']:.0%}")
    low = [c for c, b in by_cat.items() if b["total"] and b["pass_rate"] < gate["min_category_pass_rate"]]
    if low:
        reasons.append(f"categories below {gate['min_category_pass_rate']:.0%}: {', '.join(low)}")
    return {
        "overall": overall, "by_category": by_cat, "failures_by_severity": by_sev,
        "human_review_flagged": sum(r["human_review"] for r in results),
        "release_gate": {"decision": "NO-GO" if reasons else "GO", "reasons": reasons, "criteria": gate},
    }


def fingerprint(results: list[dict[str, Any]]) -> str:
    """Hash of everything that should be identical between two runs (no timestamps)."""
    stable = [{k: r[k] for k in ("id", "status", "checks", "output")} for r in results]
    return hashlib.sha256(json.dumps(stable, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def run_all(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_config()
    adapter = build_adapter(config, ROOT)
    cases = load_dataset(config)
    started = datetime.now(timezone.utc)
    results = [evaluate_case(c, adapter, config["thresholds"]) for c in cases]
    return {
        "meta": {
            "framework_version": __version__, "started_utc": started.isoformat(timespec="seconds"),
            "python": sys.version.split()[0], "platform": platform.platform(),
            "model": adapter.describe(), "dataset": config["run"]["dataset"], "test_cases": len(cases),
            "thresholds": config["thresholds"], "fingerprint": fingerprint(results),
        },
        "summary": summarise(results, config),
        "results": results,
    }


def write_outputs(run: dict[str, Any], out_dir: str | Path) -> dict[str, Path]:
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    paths = {"json": out / "results.json", "csv": out / "results.csv", "failures": out / "failures.log",
             "summary": out / "summary.json"}
    paths["json"].write_text(json.dumps(run, indent=2, ensure_ascii=False), encoding="utf-8")
    paths["summary"].write_text(json.dumps({"meta": run["meta"], "summary": run["summary"]}, indent=2,
                                           ensure_ascii=False), encoding="utf-8")
    with paths["csv"].open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["test_id", "category", "title", "severity", "mode", "status", "failed_checks",
                    "check_details", "human_review"])
        for r in run["results"]:
            w.writerow([r["id"], r["category"], r["title"], r["severity"], r["mode"], r["status"],
                        ";".join(r["failed_checks"]), " | ".join(f"{c['check']}: {c['detail']}" for c in r["checks"]),
                        "yes" if r["human_review"] else "no"])
    lines = [f"Failure log · run started {run['meta']['started_utc']} · fingerprint {run['meta']['fingerprint'][:16]}", ""]
    for r in run["results"]:
        if r["status"] == "PASS":
            continue
        lines.append(f"[{r['status']}] {r['id']} · {r['severity']} · {r['category']} · {r['title']}")
        for c in r["checks"]:
            if not c["passed"]:
                lines.append(f"    x {c['check']}: {c['detail']}")
        if r["error"]:
            lines.append(f"    error: {r['error']}")
        out_text = r["output"] if isinstance(r["output"], str) else json.dumps(r["output"], ensure_ascii=False)
        lines.append(f"    output: {str(out_text)[:300]}")
        lines.append("")
    paths["failures"].write_text("\n".join(lines), encoding="utf-8")
    return paths
