"""Redraw results/kansas.png from results/kansas.csv."""

import csv

import matplotlib.pyplot as plt

from towercheck.detect import wilson_interval


def main():
    with open("results/kansas.csv") as f:
        rows = list(csv.DictReader(f))

    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    for found, color, label in (("True", "#2a78d6", "found"), ("False", "#d1495b", "not found")):
        group = [r for r in rows if r["found"] == found]
        ax.scatter(
            [float(r["registered_height_m"]) for r in group],
            [float(r["highest_return_m"]) for r in group],
            s=16, alpha=0.75, color=color, label=f"{label} ({len(group)})",
        )
    ax.plot([0, 65], [0, 65], color="0.6", lw=1, zorder=0)
    ax.set_xlabel("Registered height (m)")
    ax.set_ylabel("Highest lidar return within 30 m (m)")
    ax.set_title("FCC-registered towers in Kansas vs USGS lidar")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("results/kansas.png", dpi=150)

    n_found = sum(r["found"] == "True" for r in rows)
    low, high = wilson_interval(n_found, len(rows))
    share = n_found / len(rows)
    print(f"{n_found}/{len(rows)} found = {share:.1%} (95% CI {low:.1%} to {high:.1%})")


if __name__ == "__main__":
    main()
