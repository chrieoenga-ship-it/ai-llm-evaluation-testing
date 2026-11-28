"""One-command evaluation run.

    python scripts/run_evaluation.py            # full run: self-tests, evaluation, reproducibility, reports
    python scripts/run_evaluation.py --no-reports

Steps
  1. Framework self-tests (pytest -m framework). The run stops if any of these fail.
  2. Evaluation suite (pytest -m llm_eval) with HTML, JUnit, JSON and CSV output.
     Failing tests here are expected: they are the model's failures, not the framework's.
  3. Reproducibility: the evaluation is executed twice more and the result fingerprints compared.
  4. Reports and charts (scripts/generate_reports.py).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from llm_eval.runner import load_config, run_all  # noqa: E402

PYTEST_DIR = ROOT / "reports" / "pytest"


def pytest_run(args: list[str], log_name: str) -> int:
    PYTEST_DIR.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    proc = subprocess.run([sys.executable, "-m", "pytest", *args], cwd=ROOT, env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    (PYTEST_DIR / log_name).write_text(proc.stdout + proc.stderr, encoding="utf-8")
    tail = [line for line in proc.stdout.splitlines() if line.strip()][-1:] or ["(no output)"]
    print("   " + tail[0])
    return proc.returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-reports", action="store_true", help="skip chart and report generation")
    args = ap.parse_args()

    print("1/4 Framework self-tests")
    code = pytest_run(["-m", "framework", "-p", "no:cacheprovider",
                       "--junitxml=reports/pytest/framework-junit.xml"], "framework-console.txt")
    if code != 0:
        print("   Self-tests failed: fix the framework before trusting any evaluation result.")
        return code

    print("2/4 Evaluation suite")
    code = pytest_run(["-m", "llm_eval", "-p", "no:cacheprovider",
                       "--html=reports/pytest/llm-evaluation-report.html", "--self-contained-html",
                       "--junitxml=reports/pytest/llm-evaluation-junit.xml"], "llm-evaluation-console.txt")
    if code not in (0, 1):  # 1 = some evaluation cases failed, which is a valid outcome
        print(f"   pytest exited with code {code}: the run did not complete.")
        return code

    print("3/4 Reproducibility check")
    config = load_config()
    pytest_run_data = json.loads((ROOT / config["run"]["results_dir"] / "results.json").read_text(encoding="utf-8"))
    repeats = [run_all(config)["meta"]["fingerprint"] for _ in range(2)]
    prints = [pytest_run_data["meta"]["fingerprint"], *repeats]
    identical = len(set(prints)) == 1
    repro = {"runs": [{"run": "pytest evaluation suite", "fingerprint": prints[0]},
                      {"run": "direct runner, repeat 1", "fingerprint": prints[1]},
                      {"run": "direct runner, repeat 2", "fingerprint": prints[2]}],
             "identical": identical,
             "note": "The fingerprint is a SHA-256 hash of every case's status, check details and model output."}
    (ROOT / "evidence").mkdir(exist_ok=True)
    (ROOT / "evidence" / "reproducibility.json").write_text(json.dumps(repro, indent=2), encoding="utf-8")
    print(f"   3 runs, fingerprints {'identical' if identical else 'DIFFERENT'} ({prints[0][:16]}...)")

    if not args.no_reports:
        print("4/4 Reports and charts")
        rc = subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_reports.py")], cwd=ROOT).returncode
        if rc != 0:
            return rc

    s = pytest_run_data["summary"]
    o = s["overall"]
    print(f"\nResult: {o['total']} cases, {o['passed']} passed, {o['failed']} failed, {o['errors']} errors "
          f"({o['pass_rate']:.1%}). Release gate: {s['release_gate']['decision']}.")
    print("HTML report: reports/pytest/llm-evaluation-report.html")
    return 0 if identical else 2


if __name__ == "__main__":
    raise SystemExit(main())
