# -*- coding: utf-8 -*-
"""Recompute the aggregate numbers of the paper from the released result files.

The script reads only what this repository ships (or the supplement's public
part): ``results/rolling_extended.csv``, ``results/rolling_summary.json``,
``results/representation*.json|csv`` and ``results/gradient_results.json``.
It does not need the construction or training code.

Run from the repository root:  python code/verify_paper_numbers.py
"""
import csv
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def load_json(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


def load_csv(name):
    with (RES / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


failures = []


def check(label, got, want, tol=0.02):
    ok = abs(got - want) <= tol
    if not ok:
        failures.append(label)
    if want != 0 and abs(want) < 1e-6:
        gs, ws = f"{got:.3e}", f"{want:.3e}"
    else:
        gs, ws = f"{got:,.4f}", f"{want:,.2f}"
    print(f"  {label:<42} {gs:>12}   paper {ws:>10}   {'OK' if ok else 'MISMATCH'}")


# ------------------------------------------------------------------ screening
rows = load_csv("rolling_extended.csv")
exact = [float(r["exact_s"]) for r in rows]
screen = [float(r["screen_s"]) for r in rows]
checks = [int(float(r["checks"])) for r in rows]
regrets = [float(r["regret"]) for r in rows]
summary = load_json("rolling_summary.json")
off = summary["offline_s"]

print("== Amortised screening (paper Table 2, Section 5.2) ==")
check("mean exhaustive time, ms", sum(exact) / len(exact) * 1000, 383.63, 0.02)
check("mean screening time, ms", sum(screen) / len(screen) * 1000, 15.84, 0.02)
check("online ratio", sum(exact) / sum(screen), 24.2, 0.05)
check("mean exact checks per batch", sum(checks) / len(checks), 1.84, 0.01)
check("maximum selection regret, CNY", max(regrets), 1.16e-10, 1e-12)
print(f"  batches                                   {len(rows):>12}   paper       1200")

hist = {k: 0 for k in ("1", "2", "3", "4-10")}
for c in checks:
    if c == 1:
        hist["1"] += 1
    elif c == 2:
        hist["2"] += 1
    elif c == 3:
        hist["3"] += 1
    elif 4 <= c <= 10:
        hist["4-10"] += 1
check("batches with 1 check", hist["1"], 626, 0)
check("batches with 2 checks", hist["2"], 320, 0)
check("batches with 3 checks", hist["3"], 144, 0)
check("batches with 4-10 checks", hist["4-10"], 110, 0)

# per-pool break-even
pools = {}
for r in rows:
    pools.setdefault(int(float(r["pool"])), []).append(r)
breaks = []
for k in sorted(pools):
    ce = 0.0
    cs = off
    first = None
    for i, r in enumerate(pools[k], start=1):
        ce += float(r["exact_s"])
        cs += float(r["screen_s"])
        if first is None and cs < ce:
            first = i
    breaks.append(first)
check("break-even pool 1", breaks[0], 192, 0)
check("break-even pool 2", breaks[1], 244, 0)
check("break-even pool 3", breaks[2], 209, 0)

print("  cumulative accounting (Table 2):")
for n in (20, 100, 200, 500, 1200):
    ce = sum(exact[:n])
    cs = off + sum(screen[:n])
    print(f"    {n:>5} batches   exhaustive {ce:>8,.2f} s   screening+build {cs:>8,.2f} s")
check("20-batch exhaustive, s", sum(exact[:20]), 8.68, 0.02)
check("20-batch screening+build, s", off + sum(screen[:20]), 79.01, 0.02)
check("500-batch saving, s", sum(exact[:500]) - off - sum(screen[:500]), 106.1, 0.1)
check("1200-batch saving, s", sum(exact) - off - sum(screen), 362.8, 0.1)

# ------------------------------------------------------------- representation
rep = load_json("representation.json")
print("\n== Representation equivalence (paper Section 3) ==")
check("direct maximum, ms", rep["cached"]["median_s"] * 1000, 8.16, 0.01)
check("batched maximum, ms", rep["neural_max"]["median_s"] * 1000, 7.48, 0.01)
check("tied ReLU chain, ms", rep["relu_chain"]["median_s"] * 1000, 10.79, 0.01)
check("chain discrepancy, CNY", rep["relu_chain"]["all_archived_max_difference"], 5.83e-11, 1e-12)

rrows = load_csv("representation_screening.csv")
same = sum(
    1
    for r in rrows
    if r["cached_chosen"] == r["max_chosen"] == r["chain_chosen"]
    and r["cached_checks"] == r["max_checks"] == r["chain_checks"]
)
check("replayed batches with identical selection", same, len(rrows), 0)
print(f"  replayed batches                          {len(rrows):>12}")
check("mean checks, dual bank on the 60 batches",
      sum(float(r["cached_checks"]) for r in rrows) / len(rrows), 2.05, 0.01)

# ---------------------------------------------------------------- gradient fit
grad = load_json("gradient_results.json")
print("\n== Capacity-matched gradient fit (paper Table 3, Section 5.3) ==")
mae = [g["test_mae"] for g in grad]
rmse = [g["test_rmse"] for g in grad]
max_over = [g["test_max_over"] for g in grad]
check("gradient MAE, mean", st.mean(mae), 5924.31, 1.0)
check("gradient MAE, sd", st.stdev(mae), 394.30, 1.0)
check("gradient RMSE, mean", st.mean(rmse), 13031.17, 1.0)
check("gradient RMSE, sd", st.stdev(rmse), 335.68, 1.0)
check("largest overestimate, mean", st.mean(max_over), 55266, 2)
check("largest overestimate, sd", st.stdev(max_over), 1538, 2)
check("overestimated decisions, min", min(g["test_over_count"] for g in grad), 1535, 0)
check("overestimated decisions, max", max(g["test_over_count"] for g in grad), 1762, 0)
check("maximum error, mean", st.mean(g["test_max_abs"] for g in grad), 164246, 5)
check("mixed batches beyond CNY 1, min", min(g["mixed_raw"]["violations"] for g in grad), 29, 0)
check("mixed batches beyond CNY 1, max", max(g["mixed_raw"]["violations"] for g in grad), 30, 0)
print(f"  bank never overestimates by more than     CNY 0.001 (dual_max_over = "
      f"{load_json('additional_audit.json')['dual_max_over']:.4f} in the audit file)")

print("\nRESULT:", "all checks passed" if not failures else f"{len(failures)} mismatch(es): {failures}")
raise SystemExit(0 if not failures else 1)
