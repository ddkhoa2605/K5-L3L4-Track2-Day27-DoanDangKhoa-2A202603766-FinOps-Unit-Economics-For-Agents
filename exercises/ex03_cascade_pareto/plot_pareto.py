"""Vẽ đường Pareto từ pareto.csv (chạy cascade.py trước). Cần matplotlib (tuỳ chọn).

    python ex03_cascade_pareto/plot_pareto.py
"""

import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("pareto.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

x = [float(r["cost_per_resolved"]) for r in rows]
y = [float(r["resolution_rate"]) * 100 for r in rows]

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(x, y, "o-")
for r, xi, yi in zip(rows, x, y):
    ax.annotate(r["threshold"], (xi, yi), textcoords="offset points", xytext=(4, -10), fontsize=8)
ax.axhline(90, color="red", linestyle="--", label="eval gate 90%")
ax.set_xlabel("Cost per resolved ticket (USD)")
ax.set_ylabel("Resolution rate (%)")
ax.set_title("Cascade Haiku -> Sonnet: Pareto (nhãn = ngưỡng confidence)")
ax.legend()
fig.tight_layout()
fig.savefig("pareto.png", dpi=150)
print("Đã ghi pareto.png")
