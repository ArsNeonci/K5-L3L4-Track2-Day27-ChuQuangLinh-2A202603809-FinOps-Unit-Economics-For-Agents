"""Regenerate offline submission evidence: python exercises/run_submission.py.

Outputs are relative to this script, independent of the working directory.
Expected FAIL candidates are recorded and verified, rather than aborting the run.
"""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

from _loader import load_impl

ROOT = Path(__file__).resolve().parent


def save_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    scripts = [
        "ex01_unit_economics/cost_calculator.py",
        "ex02_attribution/attribution.py",
        "ex03_cascade_pareto/cascade.py",
        "ex04_prompt_caching/caching.py",
        "ex05_semantic_cache_trap/trap.py",
        "ex06_log_sampling/sampler.py",
    ]
    output_dir = ROOT / "results"
    output_dir.mkdir(exist_ok=True)
    for script in scripts:
        result = subprocess.run(
            [sys.executable, str(ROOT / script)], cwd=ROOT, env=env,
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        (output_dir / (Path(script).stem + ".txt")).write_text(result.stdout, encoding="utf-8")
        if "attribution" in script:
            (ROOT / "showback.md").write_text(result.stdout, encoding="utf-8")

    cost = load_impl("ex01_unit_economics", "cost_calculator")
    ledger, summary = [], []
    for name, model, calls, resolved in (
        ("A", "claude-sonnet-5-5", 3, 92),
        ("B", "claude-haiku-5-5", 4, 70),
    ):
        tickets = cost.build_scenario(model, calls, resolved)
        for ticket in tickets:
            ledger.append({
                "config": name, "ticket_id": ticket.ticket_id,
                "model_cost_usd": sum(cost.request_cost(m, u) for m, u in ticket.calls),
                "tool_cost_usd": ticket.tool_cost_usd,
                "human_cost_usd": ticket.human_escalation_cost_usd,
                "total_cost_usd": cost.ticket_cost(ticket),
                "resolved_by_agent": ticket.resolved_by_agent,
            })
        summary.append({
            "config": name, "tickets": len(tickets), "resolved": resolved,
            "model_cost_usd": sum(row["model_cost_usd"] for row in ledger if row["config"] == name),
            "tool_cost_usd": sum(t.tool_cost_usd for t in tickets),
            "human_cost_usd": sum(t.human_escalation_cost_usd for t in tickets),
            "total_cost_usd": sum(cost.ticket_cost(t) for t in tickets),
            "cost_per_resolved": cost.cost_per_resolved_ticket(tickets),
        })
    save_csv(ROOT / "cost_ledger.csv", ledger)
    save_csv(ROOT / "cost_summary.csv", summary)

    cascade = load_impl("ex03_cascade_pareto", "cascade")
    data = cascade.generate_eval_dataset()
    thresholds = [round(i / 10, 1) for i in range(11)]
    sensitivity = []
    for human in (0.0, 1.5):
        base = cascade.large_only(data, human)
        results = cascade.sweep(data, thresholds, human)
        best = cascade.choose_threshold(results, 0.9)
        sensitivity.append({
            "human_cost_usd": human, "baseline": base, "best_cascade": best,
            "savings_vs_baseline": 1 - best["cost_per_resolved"] / base["cost_per_resolved"],
        })
        if human:
            cascade.write_csv(results, str(ROOT / "pareto_human_1_5.csv"))
    (output_dir / "cascade_sensitivity.json").write_text(
        json.dumps(sensitivity, indent=2), encoding="utf-8",
    )

    gate = load_impl("ex07_cut_gate", "gate")
    base_path = ROOT / "ex07_cut_gate/data/baseline.json"
    baseline = gate.load_json(base_path)
    slo = gate.load_json(ROOT / "ex07_cut_gate/data/slo.json")
    reports, gate_rows = [], []
    for path in sorted((ROOT / "ex07_cut_gate/data").glob("cut_*.json")):
        candidate = gate.load_json(path)
        passed, reasons = gate.validate_cut(baseline, candidate, slo)
        result = subprocess.run(
            [sys.executable, str(ROOT / "ex07_cut_gate/gate.py"), str(base_path), str(path)],
            cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
        )
        expected = 0 if passed else 1
        if result.returncode != expected:
            raise RuntimeError(f"Unexpected gate exit for {path.name}: {result.stderr}")
        reports.append(f"$ python ex07_cut_gate/gate.py ex07_cut_gate/data/baseline.json ex07_cut_gate/data/{path.name}\n"
                       + result.stdout + f"exit={result.returncode}\n")
        gate_rows.append({
            "candidate": path.stem, "eval_score": candidate["eval_score"],
            "p95_latency_ms": gate.percentile(candidate["latency_ms"], 95),
            "p95_ttft_ms": gate.percentile(candidate["ttft_ms"], 95),
            "cost_per_resolved": candidate["cost_per_resolved"],
            "savings": 1 - candidate["cost_per_resolved"] / baseline["cost_per_resolved"],
            "passed": passed, "reasons": ", ".join(reasons), "exit_code": result.returncode,
        })
    (ROOT / "gate_results.txt").write_text("\n".join(reports), encoding="utf-8")
    save_csv(ROOT / "gate_results.csv", gate_rows)

    test = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
    )
    (output_dir / "pytest.txt").write_text(test.stdout + test.stderr, encoding="utf-8")
    print(test.stdout.strip())
    test.check_returncode()
    print("Generated ledger, showback, Pareto, sensitivity, and all four gate reports.")


if __name__ == "__main__":
    main()
