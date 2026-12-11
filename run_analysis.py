"""Reproduce the thesis analysis: base valuation, 10% sensitivity table and charts."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from realoptions.schwartz_moon import Params, sensitivity, simulate

OUT = Path("results")
OUT.mkdir(exist_ok=True)
p = Params()

base = simulate(p, n_paths=10_000, seed=42)
rows = sensitivity(p, n_paths=10_000, seed=42)

# Sensitivity table (markdown)
lines = ["| Parameter (+10%) | New value | Firm value ($bn) | Share price ($) | Change |", "|---|---|---|---|---|"]
for r in rows:
    val = "" if r["value"] is None else f"{r['value']:.4g}"
    lines.append(f"| {r['parameter']} | {val} | {r['firm_value_bn']:,.0f} | {r['share_price']:,.0f} | {r['change_pct']:+.1f}% |")
(OUT / "sensitivity.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# Tornado chart
s = sorted([r for r in rows if r["parameter"] != "base"], key=lambda r: abs(r["change_pct"]))
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
colors = ["#2a6f97" if r["change_pct"] >= 0 else "#c44536" for r in s]
ax.barh([r["parameter"] for r in s], [r["change_pct"] for r in s], color=colors)
ax.axvline(0, color="#333", lw=0.8)
ax.set_xlabel("Change in firm value when the parameter is 10% higher (%)")
ax.set_title("What drives the value? Sensitivity of the Schwartz-Moon valuation")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "tornado.png")

# Distribution of simulated firm values
fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
v = base["values"]
ax.hist(v[v < np.percentile(v, 99)], bins=80, color="#2a6f97")
ax.axvline(base["firm_value_bn"], color="#c44536", lw=1.5, label=f"Mean ${base['firm_value_bn']:,.0f}bn")
ax.set_xlabel("Simulated firm value ($bn), 10,000 paths")
ax.set_ylabel("Paths")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "distribution.png")
print(f"\nBase case: firm value ${base['firm_value_bn']:,.0f}bn, ${base['share_price']:,.0f} per share")
