"""The figure of the README: what is left of the whole recording in one to four of its days."""
import pathlib

import matplotlib.pyplot as plt
import pandas as pd

INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
WAYS = {"as_is": ("#7fb5f0", "Those days as is"), "weighted": ("#0f4a96", "Those days, weighted")}
PANELS = [
    ("Hip, 2003 to 2006", "Total activity", "Total activity", "sensor on the hip"), ("Wrist, 2011 to 2014", "Total activity", "Total activity", "sensor on the wrist"),
    ("Hip, 2003 to 2006", "Sitting", "Sitting", "minutes in the day"), ("Hip, 2003 to 2006", "Sitting 30 minutes or more", "Long sitting", "30 minutes or more in a row"),
    ("Hip, 2003 to 2006", "Chance of sitting down", "Sitting down again", "chance in each active minute"),
]

plt.rcParams.update({"font.family": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 11, "text.color": INK})


def panel(ax, table, title, detail):
    ax.text(0.55, 121, title, fontsize=13, fontweight="bold")
    ax.text(0.55, 113, detail, fontsize=10, color=SOFT)
    ax.hlines([0, 25, 50, 75], 0.55, 4.45, color=GRID, lw=1, zorder=0)
    ax.hlines(100, 0.55, 4.45, color=INK, lw=1.4, zorder=1)
    for way, (color, _) in WAYS.items():
        ax.vlines(table["days"], table[f"{way}_low"], table[f"{way}_high"], color=color, lw=2.4, zorder=2)
        ax.plot(table["days"], table[way], "o-", color=color, ms=8, lw=1.6, mec="white", mew=0.8, zorder=3)
    first = table.iloc[0]
    ax.text(1.16, first["weighted_high"] + 1.5, f"{first['weighted']:.0f}%", fontsize=11, fontweight="bold", ha="right", va="bottom")
    ax.text(1.16, first["as_is"] - 5, f"{first['as_is']:.0f}%", fontsize=11, fontweight="bold", ha="left", va="top")
    ax.set(xlim=(0.45, 4.55), ylim=(-25, 127), xticks=[1, 2, 3, 4], yticks=[])
    ax.tick_params(length=0, colors=SOFT)
    ax.spines[:].set_visible(False)


if __name__ == "__main__":
    pathlib.Path("figures").mkdir(exist_ok=True)
    table = pd.read_csv("results/left.csv").query("days != 'all'").astype({"days": int})
    fig, axes = plt.subplots(1, len(PANELS), figsize=(13, 5.2))
    for ax, (device, measure, title, detail) in zip(axes, PANELS):
        panel(ax, table[(table["device"] == device) & (table["measure"] == measure)], title, detail)
    axes[0].set_yticks([0, 25, 50, 75, 100], ["Only age\nand sex", "25%", "50%", "75%", "The whole\nrecording"], fontsize=10)
    marks = [plt.Line2D([], [], color=color, marker="o", ms=8, mec="white", mew=0.8, lw=2.4) for color, _ in WAYS.values()]
    fig.legend(marks, [name for _, name in WAYS.values()], loc="upper left", bbox_to_anchor=(0.077, 0.985), ncols=2, frameon=False, columnspacing=1.8, borderpad=0, borderaxespad=0)
    fig.text(0.012, 0.022, "Days recorded, out of the four to seven that each person has. What they say about the risk of death, on people the model had not seen. Lines: 95% intervals.", fontsize=10, color=SOFT)
    fig.subplots_adjust(left=0.077, right=0.995, top=0.93, bottom=0.13, wspace=0.06)
    fig.savefig("figures/days.png", dpi=170, facecolor="white")
