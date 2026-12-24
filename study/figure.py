"""The figure of the README: what is left of the whole recording in one to four of its days."""
import pathlib

import matplotlib.pyplot as plt
import pandas as pd

INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
WAYS = {"as_is": ("#7fb5f0", "Those days as is"), "weighted": ("#0f4a96", "Those days, weighted")}
DEVICES = {"Hip, 2003 to 2006": "On the hip", "Wrist, 2011 to 2014": "On the wrist"}
MEASURES = {"Total activity": "Total activity", "Sitting": "Sitting", "Chance of sitting down": "Sitting down again", "Sitting 30 minutes or more": "Sitting 30 minutes or more"}

plt.rcParams.update({"font.family": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 11, "text.color": INK})


def panel(ax, table):
    ax.hlines([0, 25, 50, 75], 0.55, 4.45, color=GRID, lw=1, zorder=0)
    ax.hlines(100, 0.55, 4.45, color=INK, lw=1.4, zorder=1)
    for way, (color, _) in WAYS.items():
        ax.vlines(table["days"], table[f"{way}_low"], table[f"{way}_high"], color=color, lw=2.4, zorder=2)
        ax.plot(table["days"], table[way], "o-", color=color, ms=8, lw=1.6, mec="white", mew=0.8, zorder=3)
    first, look = table.iloc[0], {"fontsize": 11.5, "fontweight": "bold", "zorder": 1, "bbox": {"facecolor": "white", "edgecolor": "none", "pad": 1}}
    ax.text(1.16, first["weighted_high"] + 2.5, f"{first['weighted']:.0f}%", ha="right", va="bottom", **look)
    ax.text(1.18, first["as_is"] - 5, f"{first['as_is']:.0f}%", ha="left", va="top", **look)


if __name__ == "__main__":
    pathlib.Path("figures").mkdir(exist_ok=True)
    table = pd.read_csv("results/left.csv").query("days != 'all'").astype({"days": int})
    fig, axes = plt.subplots(2, 4, figsize=(12.4, 8.6), sharex=True, sharey=True)
    for row, (device, where) in zip(axes, DEVICES.items()):
        row[0].text(0.55, 118, where, fontsize=14, fontweight="bold")
        for ax, (measure, title) in zip(row, MEASURES.items()):
            ax.set(xlim=(0.45, 4.55), ylim=(-25, 104), xticks=[1, 2, 3, 4])
            ax.set_yticks([0, 25, 50, 75, 100], ["Only age\nand sex", "25%", "50%", "75%", "The whole\nrecording"], fontsize=10)
            ax.tick_params(length=0, colors=SOFT, labelbottom=True)
            ax.spines[:].set_visible(False)
            some = table[(table["device"] == device) & (table["measure"] == measure)]
            if len(some):
                panel(ax, some)
                ax.text(0.55, 107, title, fontsize=12.5)
            else:
                ax.axis("off")
                ax.text(0.55, 60, "On the wrist, half an hour\nwithout moving is rare: almost\nnine days in ten have none.", fontsize=11, color=SOFT, va="center", linespacing=1.5)
    marks = [plt.Line2D([], [], color=color, marker="o", ms=8, mec="white", mew=0.8, lw=2.4) for color, _ in WAYS.values()]
    fig.legend(marks, [name for _, name in WAYS.values()], loc="upper left", bbox_to_anchor=(0.078, 0.985), ncols=2, frameon=False, columnspacing=1.8, borderpad=0, borderaxespad=0)
    fig.text(0.012, 0.016, "Days recorded, out of the four to seven that each person has. What they say about who dies, in ten years on the hip and in 57 months on the wrist, on people new to the model. Lines: 95% intervals.", fontsize=10, color=SOFT)
    fig.subplots_adjust(left=0.082, right=0.995, top=0.862, bottom=0.075, wspace=0.05, hspace=0.36)
    fig.savefig("figures/days.png", dpi=170, facecolor="white")
