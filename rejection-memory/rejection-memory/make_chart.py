"""Plot rejections per task: stateless baseline vs Hindsight-backed agent."""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SURFACE, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"  # validated categorical slots 1 and 2


def main(src="results/results.json", out="results/learning_curve.png"):
    data = json.load(open(src))
    base = [r["rejections"] for r in data["baseline"]]
    mem = [r["rejections"] for r in data["hindsight"]]
    x = list(range(1, len(base) + 1))

    fig, ax = plt.subplots(figsize=(9, 5), dpi=200, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.plot(x, base, color=ORANGE, lw=2, marker="o", ms=7, mec=SURFACE, mew=2)
    ax.plot(x, mem, color=BLUE, lw=2, marker="o", ms=7, mec=SURFACE, mew=2)

    ax.text(x[-1] + 0.25, base[-1], "No memory", color=INK, va="center", fontsize=11)
    ax.text(x[-1] + 0.25, mem[-1], "With Hindsight", color=INK, va="center", fontsize=11)

    ax.set_xlim(0.5, x[-1] + 3)
    ax.set_ylim(-0.2, max(base + mem) + 0.6)
    ax.set_xticks(x)
    ax.set_yticks(range(0, int(max(base + mem)) + 1))
    ax.set_xlabel("Task number (same tasks, same simulated user)", color=INK2)
    ax.set_ylabel("Rejections before the user accepts", color=INK2)
    ax.tick_params(colors=INK2, length=0)
    ax.grid(axis="y", color=GRID, lw=1)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)

    fig.text(0.07, 0.95, "Rejections per task (lower is better)", color=INK,
             fontsize=15, fontweight="bold", ha="left")
    fig.text(0.07, 0.905,
             f"Total rejections: no memory {sum(base)}, with Hindsight {sum(mem)}",
             color=INK2, fontsize=11, ha="left")
    if data.get("mock"):
        fig.text(0.5, 0.5, "MOCK DATA - PIPELINE TEST ONLY", color="#bbbbbb",
                 fontsize=30, ha="center", va="center", rotation=20, alpha=0.6)

    fig.subplots_adjust(top=0.85, left=0.09, right=0.97, bottom=0.12)
    fig.savefig(out, facecolor=SURFACE)
    print("saved", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
