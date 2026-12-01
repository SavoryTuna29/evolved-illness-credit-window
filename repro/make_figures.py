"""Figures 1-2 of paper.md from numbers.json (run reproduce_numbers.py first). matplotlib.
  python make_figures.py   -> ../figs/fig1_windows.png, ../figs/fig2_illness_population.png
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

H = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(H, "numbers.json")))
OUT = os.path.join(H, "..", "figs")
os.makedirs(OUT, exist_ok=True)
COL = {"HAND": "#2a78d6", "EVO": "#eb6834", "TX": "#1baf7a"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
CAUSAL = {"S": (1, 3), "M": (5, 10)}
TXW = {"S": (0, 2), "M": (2, 7)}
NAME = {"S": "Delay S (1-3 steps)", "M": "Delay M (5-10 steps)"}

# Figure 1: which buffer slots evolved windows credit, against the causal (hand) and transplanted slots
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True)
for ax, dl in zip(axs, "SM"):
    inc = N[f"X2.EVO_slot_inclusion[{dl}]"][:13]
    ax.bar(range(13), inc, width=0.8, color=COL["EVO"], zorder=2, label="EVO agents crediting the slot (share)")
    lo, hi = CAUSAL[dl]
    ax.axvspan(lo - 0.5, hi + 0.5, color=COL["HAND"], alpha=0.12, zorder=0, lw=0)
    ax.plot([lo - 0.4, hi + 0.4], [1.07, 1.07], color=COL["HAND"], lw=2, solid_capstyle="butt")
    ax.text(hi + 0.6, 1.07, "HAND (causal)", color=INK, ha="left", va="center", fontsize=8)
    a, b = TXW[dl]
    ax.plot([a - 0.4, b + 0.4], [1.21, 1.21], color=COL["TX"], lw=2, solid_capstyle="butt")
    ax.text(b + 0.6, 1.21, "TX", color=INK, ha="left", va="center", fontsize=8)
    ax.set_xticks(range(13))
    ax.set_title(NAME[dl], fontsize=9, color=INK, loc="left")
    ax.set_ylim(0, 1.38)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.yaxis.grid(True, color=GRID, zorder=0)
axs[0].set_ylabel("share of EVO agents\ncrediting the slot (end of run)")
fig.supxlabel("buffer slot = steps between the eat decision and the illness signal", fontsize=9, color=INK)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_windows.png"), dpi=200)

# Figure 2: illness and population per arm (means over 20 tags, 95% bootstrap CI)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6))
arms = ("HAND", "EVO", "TX")
for ax, (key, lab) in zip(axs, (("ill_mean", "illness onset-steps per agent-step"), ("n_mean", "population n (last 5 gens)"))):
    for i, dl in enumerate("SM"):
        for j, arm in enumerate(arms):
            m, l, u = N[f"X2.{key}_{arm}[{dl}]"]
            x = i * 4 + j
            ax.errorbar([x], [m], yerr=[[m - l], [u - m]], fmt="o", ms=6, color=COL[arm], ecolor=COL[arm], elinewidth=2,
                        capsize=0, zorder=3, label=arm if i == 0 else None)
    ax.set_xticks([1, 5])
    ax.set_xticklabels([NAME["S"], NAME["M"]])
    ax.set_ylabel(lab)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    ax.set_xlim(-1, 7)
axs[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_illness_population.png"), dpi=200)
print("ok")
