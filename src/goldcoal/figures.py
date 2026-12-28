"""Static figures from the aggregate tables in results/."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "figure.facecolor": "white"})


def _title(ax, title, sub):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=26)
    ax.text(0, 1.03, sub, transform=ax.transAxes, color=MUTED, fontsize=9.5)


def above_cap(res, monthly, out):
    m = monthly.loc["2023-01":]
    y = 100 * m.X / m.B
    i = {k: j for j, k in enumerate(m.index)}
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.plot(range(len(y)), y, color=BLUE, lw=2, solid_capstyle="round")
    r = res["primary"]["h3"]
    t = [i[k] for k in ("2026-10", "2026-11", "2026-12") if k in i]
    ax.plot(t, 100 * np.array(r["x_cf"]), color=ORANGE, lw=2, marker="o", ms=6, mec="white", mew=1.5)
    ax.annotate("Expected\nwithout a cap", (t[-1], 100 * r["x_cf"][-1]), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9.5)
    ax.annotate("Actual", (t[-1], y.iloc[-1]), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9.5)
    c = i["2026-10"] - 0.5
    ax.axvline(c, color=MUTED, lw=1.5, ls=(0, (6, 4)))
    ax.text(c - 0.5, ax.get_ylim()[1], "Cap starts, 1 Oct 2026", ha="right", va="top", color=MUTED, fontsize=9.5)
    ax.set_xticks([i[k] for k in m.index if k.endswith("-01")], [k[:4] for k in m.index if k.endswith("-01")])
    ax.set_ylim(0); ax.set_xlim(-0.5, len(y) + 5.5)
    ax.yaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    _title(ax, "Heavy submitting fell when the cap began", "Papers beyond a submitter's first two in the month, per 100 papers within the first two")
    fig.tight_layout(); fig.savefig(out / "fig_above_cap.png", dpi=200); plt.close(fig)


def placebo_strip(res, placebos, out):
    T = res["primary"]["h2"]["T"]
    v = placebos["T"]
    fig, ax = plt.subplots(figsize=(8.4, 2.9))
    order = v.sort_values()
    y, seen = [], {}
    for z in order:                                       # stack dots that would overlap
        b = round(z / 0.035); seen[b] = seen.get(b, 0) + 1; y.append(seen[b])
    ax.scatter(100 * np.expm1(order), y, s=70, color=BLUE, edgecolor="white", lw=1.5, zorder=3)
    ax.scatter([100 * np.expm1(T)], [1], s=110, color=ORANGE, edgecolor="white", lw=1.5, zorder=3)
    ax.annotate("Real cap\nOct 2026", (100 * np.expm1(T), 1), xytext=(0, 12), textcoords="offset points", ha="center", fontsize=9.5)
    ax.annotate(f"{len(v)} pretend caps", (100 * np.expm1(order.median()), max(y)), xytext=(0, 12), textcoords="offset points", ha="center", fontsize=9.5)
    ax.axvline(0, color=GRID, lw=1, zorder=1)
    ax.set_ylim(0.2, max(y) + 2.2); ax.set_yticks([]); ax.tick_params(length=0)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:+.0f}%" if x else "0")
    ax.set_xlabel("Estimated change in heavy submitting")
    _title(ax, "The real cap stands apart from every pretend one", "Same estimator applied to each month from 2023 on in which no cap began")
    fig.tight_layout(); fig.savefig(out / "fig_placebos.png", dpi=200); plt.close(fig)


def main(root="results"):
    root = Path(root)
    res = json.loads((root / "summary.json").read_text())
    above_cap(res, pd.read_csv(root / "monthly.csv", index_col=0), root)
    placebo_strip(res, pd.read_csv(root / "placebos_h2.csv", index_col=0), root)


if __name__ == "__main__":
    main()
