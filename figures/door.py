"""Draw the door: how often an author's honest work is both done and read, as AI makes doing and faking cheaper.

The model is in the README. Every number here is made up to show the shape.
Run:  python figures/door.py     (needs numpy and matplotlib; writes figures/door.png)
"""
from math import erf, exp, log, sqrt
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
SPREAD = 0.6                                       # how much costs differ between people
KNOWN, UNKNOWN = 0.75, 0.35                        # chance the author is honest, judged by name alone
READ = np.linspace(1e-3, 1, 2000)                  # reading rates to try


def share(x, spread=SPREAD):
    """Share of people whose personal cost multiple is below x (log-normal, middle person = 1)."""
    return 0.0 if x <= 0 else 0.5 * (1 + erf(log(x) / spread / sqrt(2)))


def access(p, e, c, gain=1.0, loss=1.0):
    """Best equilibrium: the highest reading rate at which reading still pays. Returns rate x share doing the work.

    The prize for being read is 1. `e` is the middle person's cost of honest work and `c` of a fake.
    """
    for s in READ[::-1]:
        honest, fake = share(s / e), share(s / c)
        if p * honest * gain >= (1 - p) * fake * loss:
            return float(s * honest)
    return 0.0


def main():
    ai = np.linspace(0, 8, 161)                    # how far AI has come; costs fall by a constant rate per step
    e0, c0 = 2.5, 7.5                              # at the start doing is dear and faking three times dearer
    panels = {
        "Doing and faking get cheaper at the same rate": lambda a: (e0 * exp(-.7 * a), c0 * exp(-.7 * a)),
        "Faking gets cheaper faster": lambda a: (e0 * exp(-.7 * a), c0 * exp(-.95 * a)),
    }
    cross = log(c0 / e0) / .25                     # where faking becomes cheaper than doing (right panel only)
    data = {t: {n: [access(p, *f(a)) for a in ai] for n, p in (("known", KNOWN), ("unknown", UNKNOWN))} for t, f in panels.items()}

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    ink, soft, colour = "#1f1f1e", "#6b6a66", {"known": "#2a78d6", "unknown": "#eb6834"}
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.1), sharey=True, facecolor="#fcfcfb")
    for ax, (title, d) in zip(axes, data.items()):
        ax.set_facecolor("#fcfcfb")
        for name in ("known", "unknown"):
            ax.plot(ai, d[name], color=colour[name], lw=2, solid_capstyle="round")
        ax.set_title(title, loc="left", color=ink, fontsize=12, pad=10)
        ax.set_ylim(0, 1.06); ax.set_xlim(0, 8); ax.set_xticks([])
        ax.set_yticks([0, .25, .5, .75, 1], ["0", "25%", "50%", "75%", "100%"])
        ax.grid(axis="y", color="#e6e5e1", lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors=soft)
        for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color("#c9c8c3")
        ax.set_xlabel("AI gets better →", color=soft)
        ax.text(5.6, .93, "Known author", color=ink, va="top")
    axes[0].text(4.55, .36, "Unknown author", color=ink)
    axes[1].text(2.62, .5, "Unknown\nauthor", color=ink, va="center")
    axes[1].axvline(cross, color=soft, lw=1, ls=(0, (3, 3)), ymax=.72)
    axes[1].text(cross + .12, .62, "From here faking is\ncheaper than doing", color=soft, fontsize=10, va="bottom")
    fig.suptitle("The door opens for unknown authors, then shuts", x=.012, ha="left", color=ink, fontsize=14, fontweight="bold")
    fig.text(.012, .875, "Share of honest authors whose work is both done and read. Simulated with made-up numbers.", color=soft, fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(OUT / "door.png", dpi=200, facecolor=fig.get_facecolor())
    for t, d in data.items():
        u = np.array(d["unknown"]); i = u.argmax()
        print(f"{t}: unknown starts {u[0]:.2f}, peaks {u[i]:.2f} at {ai[i]:.2f}, ends {u[-1]:.3f}; known ends {d['known'][-1]:.2f}, lowest after start {min(d['known']):.2f}")
    print("crossing at", round(cross, 2))


if __name__ == "__main__":
    main()
