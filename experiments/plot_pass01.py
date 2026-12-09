"""Optional report figure. Usage: python plot_pass01.py DATA_DIRECTORY OUTPUT.png"""
import csv
import gzip
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot(directory, output):
    with (directory / "summary.csv").open(newline="", encoding="ascii") as source:
        rows = list(csv.DictReader(source))
    data = gzip.decompress((directory / "traces.bin.gz").read_bytes())
    variants = {"control": "Témoin · r/4", "inhibit-half": "Inhibition r/2",
                "inhibit-full": "Inhibition r"}
    figure, axes = plt.subplots(1, 3, figsize=(10, 3.5), sharex=True, sharey=True,
                                layout="constrained")
    offset = 0
    for row in rows:
        end = offset + 48 * int(row["ticks"])
        if row["variant"] in variants and row["scenario"] == "pulse" and row["amplitude"] == "128":
            ax = axes[list(variants).index(row["variant"])]
            # The pulse scenarios start from rest at tick zero.
            x, r = [0], [0]
            for pos in range(offset, offset + 64 * 48, 48):
                cells = data[pos + 16:pos + 48]
                x.append(sum(cells[::2]))
                r.append(sum(cells[1::2]))
            ax.step(range(65), x, where="post", label="Signal", color="#174b83", lw=2)
            ax.step(range(65), r, where="post", label="Charge", color="#a74416",
                    ls="--", lw=2)
            ax.set(title=variants[row["variant"]], xlabel="Tick", xlim=(0, 64),
                   ylim=(-110, 4240), xticks=[0, 16, 32, 48, 64],
                   yticks=[0, 1020, 2040, 3060, 4080])
            ax.grid(axis="y", alpha=0.25)
            ax.spines[["right", "top"]].set_visible(False)
        offset = end
    axes[0].set_ylabel("Somme sur les 16 cellules")
    axes[0].legend(loc="lower right", frameon=False)
    figure.suptitle("E0 · Une impulsion de 128 au tick 1, puis silence",
                    fontsize=14, fontweight="bold")
    figure.savefig(output, dpi=150)
    plt.close(figure)


if __name__ == "__main__":
    plot(Path(sys.argv[1]), Path(sys.argv[2]))
