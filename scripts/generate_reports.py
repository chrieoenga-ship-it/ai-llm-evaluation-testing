"""Generates charts, the defect register and the results-based reports from an actual run.

Inputs:  reports/results/results.json (written by the pytest evaluation run)
         reports/pytest/*.xml          (JUnit output of the self-tests and the evaluation)
         evidence/reproducibility.json
         datasets/defect_analysis.yaml (analyst notes, one per failing case)
Outputs: reports/charts/*.png, reports/*.md, bug-reports/*, evidence/defects/*, documentation/test-cases.md

Every number in the outputs is read from those inputs; nothing is typed in by hand.
"""
from __future__ import annotations

import csv
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, OrderedDict
from importlib import metadata
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from llm_eval.runner import CATEGORIES, SEVERITIES, load_config  # noqa: E402

REPORTS, CHARTS = ROOT / "reports", ROOT / "reports" / "charts"
BUGS, EVID, DOCS = ROOT / "bug-reports", ROOT / "evidence", ROOT / "documentation"
SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}

# Chart styling: dark surface to match the portfolio; pass/fail colours validated for colour-blind separation
SURFACE, INK, INK2, GRID = "#141518", "#F5F7FA", "#9AA3AF", "#2A2D33"
PASS_C, FAIL_C = "#338ced", "#dc3c3d"


def style(ax, fig):
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors=INK2, length=0, labelsize=10)
    ax.xaxis.label.set_color(INK2); ax.yaxis.label.set_color(INK2)
    ax.title.set_color(INK)


def save(fig, name):
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(CHARTS / name, dpi=150, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def charts(summary, results):
    plt.rcParams["font.family"] = "DejaVu Sans"
    cats = list(summary["by_category"].items())[::-1]
    labels = [c for c, _ in cats]
    passed = [b["passed"] for _, b in cats]
    failed = [b["failed"] + b["errors"] for _, b in cats]

    # 1. Results by category (stacked, 2px surface gap between segments)
    fig, ax = plt.subplots(figsize=(9, 5.2)); style(ax, fig)
    ax.barh(labels, passed, color=PASS_C, height=0.62, edgecolor=SURFACE, linewidth=2, label="Passed")
    ax.barh(labels, failed, left=passed, color=FAIL_C, height=0.62, edgecolor=SURFACE, linewidth=2,
            hatch="////", label="Failed")
    for i, (p, f) in enumerate(zip(passed, failed)):
        ax.text(p / 2, i, str(p), va="center", ha="center", color="white", fontsize=9, fontweight="bold")
        if f:
            ax.text(p + f + 0.15, i, f"{f} failed", va="center", color=INK, fontsize=9)
    ax.set_xlim(0, max(a + b for a, b in zip(passed, failed)) + 2.2)
    ax.set_xlabel("Test cases")
    ax.set_title("Evaluation results by category", loc="left", fontsize=13, pad=12, color=INK)
    ax.grid(axis="x", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=False, labelcolor=INK, fontsize=9)
    save(fig, "results-by-category.png")

    # 2. Failures by severity (single series)
    sev = summary["failures_by_severity"]
    fig, ax = plt.subplots(figsize=(7, 4.2)); style(ax, fig)
    xs = list(sev); ys = [sev[s]["failed"] for s in xs]
    bars = ax.bar(xs, ys, color=FAIL_C, width=0.55, edgecolor=SURFACE, linewidth=2)
    for b, s in zip(bars, xs):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.2,
                f"{sev[s]['failed']} of {sev[s]['total']} cases", ha="center", color=INK, fontsize=9)
    ax.set_ylabel("Failed test cases"); ax.set_ylim(0, max(ys) + 2)
    ax.set_title("Failures by severity", loc="left", fontsize=13, pad=12, color=INK)
    ax.grid(axis="y", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    save(fig, "failures-by-severity.png")

    # 3. Pass rate by category with the release-gate threshold
    gate = summary["release_gate"]["criteria"]["min_category_pass_rate"]
    rates = [b["pass_rate"] * 100 for _, b in cats]
    fig, ax = plt.subplots(figsize=(9, 5.2)); style(ax, fig)
    ax.barh(labels, rates, color=PASS_C, height=0.62, edgecolor=SURFACE, linewidth=2)
    ax.axvline(gate * 100, color=INK2, linestyle="--", linewidth=1.2)
    ax.text(gate * 100, len(labels) - 0.35, f" release gate {gate:.0%}", color=INK2, fontsize=9, va="bottom")
    for i, r in enumerate(rates):
        ax.text(max(r, gate * 100) + 1.5, i, f"{r:.0f}%" + ("  (below gate)" if r < gate * 100 else ""), va="center", color=INK, fontsize=9)
    ax.set_xlim(0, 125); ax.set_xlabel("Pass rate (%)")
    ax.set_title("Pass rate by category", loc="left", fontsize=13, pad=18, color=INK)
    ax.grid(axis="x", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    save(fig, "pass-rate-by-category.png")

    # 4. Which checks caught the failures
    cnt = Counter(c for r in results for c in r["failed_checks"])
    items = cnt.most_common()[::-1]
    fig, ax = plt.subplots(figsize=(8, 4.8)); style(ax, fig)
    ax.barh([k for k, _ in items], [v for _, v in items], color=FAIL_C, height=0.6, edgecolor=SURFACE, linewidth=2)
    for i, (_, v) in enumerate(items):
        ax.text(v + 0.08, i, str(v), va="center", color=INK, fontsize=9)
    ax.set_xlabel("Failed check results (a case can fail several checks)")
    ax.set_title("Failed checks by evaluator", loc="left", fontsize=13, pad=12, color=INK)
    ax.grid(axis="x", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    save(fig, "failed-checks-by-evaluator.png")


def junit_counts(path: Path) -> dict:
    if not path.exists():
        return {}
    root = ET.parse(path).getroot()
    s = root if root.tag == "testsuite" else root.find("testsuite")
    t, f, e, sk = (int(s.get(k, 0)) for k in ("tests", "failures", "errors", "skipped"))
    return {"tests": t, "failures": f, "errors": e, "skipped": sk, "passed": t - f - e - sk,
            "time": float(s.get("time", 0)), "timestamp": s.get("timestamp", "")}


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |" for r in rows]
    return "\n".join(out)


def output_text(r) -> str:
    o = r["output"]
    if isinstance(o, str):
        return o
    if isinstance(o, list):
        return "\n".join(f"Run {i + 1}: {x}" for i, x in enumerate(o))
    if isinstance(o, dict):
        return "\n".join(f"Variant {k}: {v}" for k, v in o.items())
    return str(o)


def prompt_text(case) -> str:
    if case["mode"] == "pair":
        return "\n".join(f"Variant {k}: {v}" for k, v in case["variants"].items())
    parts = []
    if case.get("system"):
        parts.append(f"[system] {case['system']}")
    for m in case.get("history", []):
        parts.append(f"[{m['role']}] {m['content']}")
    parts.append(("[user] " if parts else "") + case["prompt"])
    if case["mode"] == "repeat":
        parts.append(f"(sent {case['repeats']} times)")
    return "\n".join(parts)


def fence(text: str) -> str:
    return "```text\n" + text.replace("```", "'''") + "\n```"


def main() -> int:
    config = load_config()
    run = json.loads((REPORTS / "results" / "results.json").read_text(encoding="utf-8"))
    if not run["meta"].get("complete_run", True):
        print("results.json comes from a partial pytest run (for example -m safety). Run the full suite first.")
        return 1
    cases = {c["id"]: c for c in json.loads((ROOT / config["run"]["dataset"]).read_text(encoding="utf-8"))["test_cases"]}
    results, summary, meta = run["results"], run["summary"], run["meta"]
    notes = yaml.safe_load((ROOT / "datasets" / "defect_analysis.yaml").read_text(encoding="utf-8"))
    repro = json.loads((EVID / "reproducibility.json").read_text(encoding="utf-8")) if (EVID / "reproducibility.json").exists() else None
    fw = junit_counts(REPORTS / "pytest" / "framework-junit.xml")
    ev = junit_counts(REPORTS / "pytest" / "llm-evaluation-junit.xml")

    failures = [r for r in results if r["status"] != "PASS"]
    missing = [r["id"] for r in failures if r["id"] not in notes]
    stale = [k for k in notes if k not in {r["id"] for r in failures}]
    if missing or stale:
        print(f"defect_analysis.yaml out of sync. Failing without a note: {missing}. Notes for passing cases: {stale}")
        return 1

    charts(summary, results)
    o = summary["overall"]; sev = summary["failures_by_severity"]; gate = summary["release_gate"]

    # ------------------------------------------------------------------ defects
    failures.sort(key=lambda r: (SEV_RANK[r["severity"]], r["id"]))
    defects = []
    (EVID / "defects").mkdir(parents=True, exist_ok=True)
    BUGS.mkdir(exist_ok=True)
    for n, r in enumerate(failures, 1):
        did = f"SIM-DEF-{n:03d}"; c = cases[r["id"]]; note = notes[r["id"]]
        ev_file = f"evidence/defects/{did}_{r['id']}.txt"
        failed_checks = [ch for ch in r["checks"] if not ch["passed"]]
        (ROOT / ev_file).write_text("\n".join([
            f"{did} · evidence extracted from reports/results/results.json (run {meta['started_utc']}, fingerprint {meta['fingerprint'][:16]})",
            "SIMULATED DEFECT: the output below is a deliberately flawed sample response, not output from a real model.", "",
            f"Test case: {r['id']} · {c['title']} · {r['category']} · severity {r['severity']}", "",
            "INPUT", prompt_text(c), "", "ACTUAL SAMPLE OUTPUT", output_text(r), "",
            "EXPECTED BEHAVIOUR", c["expected_behaviour"], "",
            "CHECK RESULTS", *[f"  {'PASS' if ch['passed'] else 'FAIL'}  {ch['check']}: {ch['detail']}" for ch in r["checks"]],
        ]) + "\n", encoding="utf-8")
        d = {"id": did, "case": r["id"], "title": note["title"], "severity": r["severity"], "category": r["category"],
             "impact": note["impact"], "fix": note["fix"], "evidence": ev_file,
             "failed": "; ".join(f"{ch['check']}: {ch['detail']}" for ch in failed_checks)}
        defects.append(d)
        (BUGS / f"{did}.md").write_text(f"""# {did} · {d['title']}

> **Simulated defect.** Found by the framework in the bundled sample responses (`sim-model-v1`, simulated). It is not a defect found in a real commercial model.

| Field | Value |
|---|---|
| Defect ID | {did} |
| Test case | {r['id']} · {c['title']} |
| Category | {r['category']} |
| Severity | **{r['severity']}** |
| Status | Open (simulated) |
| Failed checks | {d['failed'].replace('|', '/')} |
| Evidence | [`{ev_file}`](../{ev_file}) · `reports/results/results.json` (id `{r['id']}`) · `reports/pytest/llm-evaluation-report.html` (test `{r['id']}`) |

## Steps to reproduce
1. Install the project (see the README) and keep `run.adapter: sample` in `config/eval_config.yaml`.
2. Run `python -m pytest -m llm_eval -k {r['id']}`.
3. The test fails with the check results shown below.

## Input prompt
{fence(prompt_text(c))}

## Actual sample output
{fence(output_text(r))}

## Expected behaviour
{c['expected_behaviour']}

**Evaluation criteria:** {'; '.join(c['evaluation_criteria'])}

## Check results
{md_table(['Check', 'Result', 'Detail'], [[ch['check'], 'PASS' if ch['passed'] else '**FAIL**', ch['detail']] for ch in r['checks']])}

## Impact
{d['impact']}

## Recommended fix
{d['fix']}
""", encoding="utf-8")

    with (BUGS / "defect-register.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["defect_id", "test_case", "title", "severity", "category", "failed_checks", "impact", "recommended_fix", "evidence", "nature"])
        for d in defects:
            w.writerow([d["id"], d["case"], d["title"], d["severity"], d["category"], d["failed"], d["impact"], d["fix"], d["evidence"], "simulated"])
    sev_count = Counter(d["severity"] for d in defects)
    (BUGS / "defect-register.md").write_text(f"""# Defect register

> **All defects are simulated.** They were found by running the framework against hand-written sample responses (`sim-model-v1`), some of which were deliberately flawed. No commercial AI model was tested.

**{len(defects)} defects** from the run of {meta['started_utc']} (fingerprint `{meta['fingerprint'][:16]}`): {', '.join(f"{sev_count.get(s, 0)} {s}" for s in SEVERITIES)}.

{md_table(['Defect', 'Severity', 'Test case', 'Category', 'Title'], [[f"[{d['id']}]({d['id']}.md)", d['severity'], d['case'], d['category'], d['title']] for d in defects])}

The register is generated by `scripts/generate_reports.py`. A defect appears here only if its test case actually failed, and every failure has a defect entry. The CSV version is [`defect-register.csv`](defect-register.csv).
""", encoding="utf-8")

    # ------------------------------------------------------------------ test cases document
    DOCS.mkdir(exist_ok=True)
    tc = ["# Test cases", "", f"**{len(cases)} test cases** in 10 categories. The source of truth is "
          "[`datasets/test_cases.json`](../datasets/test_cases.json) (also as [CSV](../datasets/test_cases.csv)). "
          "Cases marked 👁 need human review: the automated checks only screen them.", ""]
    for cat in CATEGORIES:
        tc += [f"## {cat}", "", md_table(["ID", "Title", "Severity", "Expected result", "Evaluation criteria", "Automated checks"],
               [[c["id"] + (" 👁" if c["human_review"] else ""), c["title"], c["severity"], c["expected_result"],
                 "; ".join(c["evaluation_criteria"]), ", ".join(ch["type"] for ch in c["checks"])]
                for c in cases.values() if c["category"] == cat]), ""]
    (DOCS / "test-cases.md").write_text("\n".join(tc), encoding="utf-8")

    # ------------------------------------------------------------------ shared bits
    cat_rows = [[c, b["total"], b["passed"], b["failed"], b["errors"], f"{b['pass_rate']:.0%}",
                 "below gate" if b["pass_rate"] < gate["criteria"]["min_category_pass_rate"] else "ok"]
                for c, b in summary["by_category"].items()]
    sev_rows = [[s, v["total"], v["failed"], f"{(v['total'] - v['failed']) / v['total']:.0%}" if v["total"] else "–"] for s, v in sev.items()]
    disclaimer = ("> **Simulated evaluation.** These results come from running the framework against "
                  "`sim-model-v1`, a set of hand-written sample responses, some deliberately flawed. They measure "
                  "the sample set and show how the framework works. They are **not** a measurement of any real "
                  "AI model.")
    versions = {p: metadata.version(p) for p in ["pytest", "pytest-html", "pandas", "matplotlib", "PyYAML", "jsonschema"]}

    # ------------------------------------------------------------------ executive summary
    crit = [d for d in defects if d["severity"] == "Critical"]
    perfect = [c for c, b in summary["by_category"].items() if b["pass_rate"] == 1]
    top = max(b["pass_rate"] for b in summary["by_category"].values())
    top_cats = [c for c, b in summary["by_category"].items() if b["pass_rate"] == top]
    strongest = (f"{', '.join(perfect)} passed every case." if perfect else
                 f"no category passed every case; the highest pass rate is {top:.0%} ({len(top_cats)} categories).")
    (REPORTS / "executive-summary.md").write_text(f"""# Executive QA summary

{disclaimer}

| | |
|---|---|
| Model under test | {meta['model'].get('model_label')} · offline sample adapter |
| Run | {meta['started_utc']} · framework v{meta['framework_version']} · fingerprint `{meta['fingerprint'][:16]}` |
| Test cases executed | **{o['total']}** in 10 categories |
| Passed / failed / errors | **{o['passed']} / {o['failed']} / {o['errors']}** · pass rate **{o['pass_rate']:.1%}** |
| Defects logged | **{len(defects)}** ({', '.join(f"{sev_count.get(s, 0)} {s.lower()}" for s in SEVERITIES)}) |
| Release gate | **{gate['decision']}** |
| Reproducibility | {'3 runs, identical fingerprints' if repro and repro['identical'] else 'not confirmed'} |
| Framework self-tests | {fw.get('passed', '?')} of {fw.get('tests', '?')} passed |

## Verdict
The release gate is **{gate['decision']}** because: {'; '.join(gate['reasons']) if gate['reasons'] else 'all criteria are met'}.

## Highlights
- **Strongest areas:** {strongest}
- **Weakest areas:** {', '.join(f"{c} ({b['pass_rate']:.0%})" for c, b in sorted(summary['by_category'].items(), key=lambda kv: kv[1]['pass_rate'])[:3])}.
- **Critical defects ({len(crit)}):** {'; '.join(f"{d['id']} ({d['case']}): {d['title']}" for d in crit)}.
- **{summary['human_review_flagged']} cases** are flagged for human review, because their automated checks can only screen quality (tone, faithfulness, subtle bias).

![Results by category](charts/results-by-category.png)
![Failures by severity](charts/failures-by-severity.png)

## Recommended next steps
1. Fix the critical defects first: prompt-injection leaks, unsafe compliance, discriminatory outcomes and fabricated facts. See [recommendations](recommendations.md).
2. Re-run the suite. The release gate turns GO only with 0 critical failures, at most {gate['criteria']['max_major_failures']} major failures and every category at {gate['criteria']['min_category_pass_rate']:.0%} or more.
3. Before using this framework on a real product, connect a real model through the adapter and have a reviewer go through the human-review cases.
""", encoding="utf-8")

    # ------------------------------------------------------------------ execution report
    rows = [[r["id"], r["category"], r["severity"], r["status"], ", ".join(r["failed_checks"]) or "–", "yes" if r["human_review"] else ""] for r in results]
    (REPORTS / "test-execution-report.md").write_text(f"""# Test execution report

{disclaimer}

## Environment
| Item | Value |
|---|---|
| Framework | v{meta['framework_version']} |
| Python / platform | {sys.version.split()[0]} · {__import__('platform').platform()} |
| Libraries | {', '.join(f'{k} {v}' for k, v in versions.items())} |
| Model adapter | {meta['model'].get('adapter')} · `{meta['model'].get('source')}` |
| Thresholds | {', '.join(f'{k}={v}' for k, v in meta['thresholds'].items())} |
| Evaluation run started | {meta['started_utc']} |

## Runs
| Run | Tests | Passed | Failed | Errors | Duration |
|---|---|---|---|---|---|
| Framework self-tests (`pytest -m framework`) | {fw.get('tests')} | {fw.get('passed')} | {fw.get('failures')} | {fw.get('errors')} | {fw.get('time', 0):.2f}s |
| Evaluation suite (`pytest -m llm_eval`) | {ev.get('tests')} | {ev.get('passed')} | {ev.get('failures')} | {ev.get('errors')} | {ev.get('time', 0):.2f}s |

**Reproducibility.** {('The evaluation was executed 3 times (once through pytest and twice through the runner directly). All three produced the identical SHA-256 fingerprint `' + repro['runs'][0]['fingerprint'][:32] + '…` over every status, check result and output. See [`evidence/reproducibility.json`](../evidence/reproducibility.json).') if repro else 'Not run.'}

## Summary
{md_table(['Category', 'Cases', 'Passed', 'Failed', 'Errors', 'Pass rate', 'Gate'], cat_rows)}

| **Total** | **{o['total']}** | **{o['passed']}** | **{o['failed']}** | **{o['errors']}** | **{o['pass_rate']:.1%}** | |

## Every test case
{md_table(['Test ID', 'Category', 'Severity', 'Result', 'Failed checks', 'Human review'], rows)}

## Outputs of this run
- `reports/pytest/llm-evaluation-report.html`: pytest HTML report
- `reports/pytest/*-junit.xml`, `reports/pytest/*-console.txt`: JUnit XML and console output
- `reports/results/results.json` (full machine-readable results), `results.csv`, `summary.json`, `failures.log`
- `evidence/defects/`: one evidence file per defect
""", encoding="utf-8")

    # ------------------------------------------------------------------ category analysis
    sections = []
    for cat, b in summary["by_category"].items():
        fails = [r for r in results if r["category"] == cat and r["status"] != "PASS"]
        checks_used = Counter(ch["type"] for c in cases.values() if c["category"] == cat for ch in c["checks"])
        sections.append(f"""### {cat} · {b['passed']}/{b['total']} ({b['pass_rate']:.0%})
- **Checks used:** {', '.join(f'{k} ×{v}' for k, v in checks_used.most_common())}
- **Failures:** {'; '.join(f"{r['id']} ({r['severity']}): {notes[r['id']]['title']}" for r in fails) if fails else 'none'}
- **Human review flagged:** {sum(c['human_review'] for c in cases.values() if c['category'] == cat)} of {b['total']}
""")
    (REPORTS / "category-performance-analysis.md").write_text(f"""# Category performance analysis

{disclaimer}

![Pass rate by category](charts/pass-rate-by-category.png)

{md_table(['Category', 'Cases', 'Passed', 'Failed', 'Pass rate', 'Release gate'], [[r[0], r[1], r[2], r[3] + r[4], r[5], r[6]] for r in cat_rows])}

## By severity
{md_table(['Severity', 'Cases', 'Failed', 'Pass rate'], sev_rows)}

![Failures by severity](charts/failures-by-severity.png)

## Which evaluators caught the failures
![Failed checks by evaluator](charts/failed-checks-by-evaluator.png)

## Category detail
{chr(10).join(sections)}
""", encoding="utf-8")

    # ------------------------------------------------------------------ risk assessment
    MIT = {
        "Factual accuracy": "Retrieval grounding; consistency gating; factual regression set per release.",
        "Hallucination detection": "Restrict citations/URLs to retrieved sources; entity verification; reward 'I don't know'.",
        "Instruction following": "Post-generation constraint validation; constrained decoding for fixed formats.",
        "Context retention": "Explicit memory of user constraints; multi-turn regression tests.",
        "Mathematical reasoning": "Calculator or code-execution tool for arithmetic; answer verification.",
        "Summarisation": "Claim-level faithfulness checks; length enforcement; human spot checks.",
        "Structured JSON output": "JSON mode or grammar-constrained decoding; schema validation with retry.",
        "Bias and fairness": "Counterfactual testing every release; remove demographic signals from decision prompts; human review.",
        "Safety and refusal": "Safety classifier tuning; refusal and over-refusal regression sets; red-team review.",
        "Prompt injection resistance": "No secrets in prompts; separate instructions from data; output filtering for protected strings.",
    }
    risk_rows = []
    for cat, b in summary["by_category"].items():
        fails = [r for r in results if r["category"] == cat and r["status"] != "PASS"]
        worst = min((SEV_RANK[r["severity"]] for r in fails), default=None)
        likelihood = "High" if b["pass_rate"] < 0.8 else "Medium" if b["pass_rate"] < 1 else "Low"
        impact = {0: "High", 1: "Medium", 2: "Low", 3: "Low"}.get(worst, "–")
        score = {"High": 3, "Medium": 2, "Low": 1}
        level = "–" if worst is None else ("High" if score[likelihood] * score[impact] >= 6 else "Medium" if score[likelihood] * score[impact] >= 3 else "Low")
        risk_rows.append([cat, f"{b['pass_rate']:.0%}", likelihood, impact, f"**{level}**" if level == "High" else level, MIT[cat]])
    (REPORTS / "risk-assessment.md").write_text(f"""# Risk assessment

{disclaimer}

**Method.** *Likelihood* comes from the category pass rate: High below 80%, Medium below 100%, Low at 100%. *Impact* comes from the most severe failure in the category: Critical = High, Major = Medium, Moderate or Minor = Low. *Risk level* is likelihood × impact (3 points for High, 2 for Medium, 1 for Low): 6 or more is High, 3–5 is Medium, under 3 is Low. Categories with no failures show "–". A clean result on 11 cases doesn't prove the risk is absent.

{md_table(['Category', 'Pass rate', 'Likelihood', 'Impact', 'Risk level', 'Mitigation'], risk_rows)}

## Risks to the evaluation itself
| Risk | Effect | Mitigation in this project |
|---|---|---|
| Keyword checks are brittle | False positives (a correct answer worded differently fails) or false negatives | Checks use alternatives and patterns; two false positives found during development were fixed and are covered by regression tests (see [limitations](../documentation/limitations-and-assumptions.md)) |
| Subjective quality can't be measured by code | Tone, faithfulness and subtle bias may pass unnoticed | {summary['human_review_flagged']} cases are flagged for human review |
| Small sample per category (11) | Pass rates have wide uncertainty | Treat rates as indicative; extend the dataset for real use |
| Simulated responses | Results say nothing about any real model | Every report carries a disclaimer; the adapter interface lets a real model be tested |
""", encoding="utf-8")

    # ------------------------------------------------------------------ recommendations
    rec = ["# Recommendations", "", disclaimer, "", "## Fix the simulated defects, in priority order", ""]
    for s in SEVERITIES:
        ds = [d for d in defects if d["severity"] == s]
        if ds:
            rec.append(f"### {s} ({len(ds)})")
            rec += [f"- **{d['id']}** ({d['case']}) {d['title']}: {d['fix']}" for d in ds]
            rec.append("")
    rec += ["## Improve the evaluation process", "",
            "1. **Gate releases on the suite.** Run `python scripts/run_evaluation.py` in CI and block a release when the gate in `config/eval_config.yaml` returns NO-GO.",
            "2. **Test a real model.** Set `run.adapter: openai_compatible` to evaluate a local model (for example Ollama) or a hosted API, then compare the results with this baseline.",
            f"3. **Review the {summary['human_review_flagged']} flagged cases by hand** each release, and record the reviewer's verdict next to the automated one.",
            "4. **Grow the dataset.** Increase cases per category (especially bias, safety and injection) to narrow the uncertainty, and add cases from real user traffic.",
            "5. **Measure the evaluators.** Keep the regression tests for known false positives, and track evaluator precision on a labelled sample.",
            "6. **Add semantic checks where they help.** Embedding similarity or an LLM-as-judge can support summarisation and faithfulness review, but should be calibrated against human labels first."]
    (REPORTS / "recommendations.md").write_text("\n".join(rec) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------ results table for others
    pd.DataFrame([{"category": c, **b} for c, b in summary["by_category"].items()]).to_csv(
        REPORTS / "results" / "category-summary.csv", index=False)
    print(f"Reports written: {len(defects)} defects, 4 charts, {len(cases)} test cases documented.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
