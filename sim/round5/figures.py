"""Plot measured frequency responses, both steps and all stress cases."""

import argparse
import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(path):
    with np.load(path / "nominal.npz") as nominal, np.load(path / "direct_port/curves.npz") as direct:
        fig, axs = plt.subplots(2, 2, figsize=(11.5, 7.3), layout="constrained")
        colors = ("#13637b", "#b55327")
        for data, name, color in ((direct, "Direct port", colors[1]), (nominal, "Adapted port", colors[0])):
            f = data["freq_Hz"] / 1e6
            axs[0, 0].semilogx(f, 20 * np.log10(abs(data["dm"])), label=name, color=color)
            t = data["time_s"] * 1e9
            axs[0, 1].plot(t, data["step_V"] * 1e3, label=name, color=color)
        axs[0, 0].set(
            xlim=(0.001, 3000),
            ylim=(-60, 85),
            xlabel="Frequency (MHz)",
            ylabel="Differential return ratio (dB)",
        )
        axs[0, 0].axhline(0, lw=0.9, color="#444")
        axs[0, 1].set(xlim=(15, 120), xlabel="Time (ns)", ylabel="Differential output (mV)")
        axs[0, 1].axhline(250, lw=0.75, ls=":", color="#444")
        axs[0, 0].legend(frameon=False)
        f = nominal["freq_Hz"] / 1e6
        for k, name, color in (("dm", "Differential", colors[0]), ("cm", "Common mode", colors[1])):
            axs[1, 0].semilogx(f, 20 * np.log10(abs(nominal[k])), label=name, color=color)
        axs[1, 0].set(
            xlim=(0.001, 3000),
            ylim=(-70, 90),
            xlabel="Frequency (MHz)",
            ylabel="Adapted port return ratio (dB)",
        )
        axs[1, 0].axhline(0, lw=0.9, color="#444")
        axs[1, 0].legend(frameon=False)
        with (path / "pvt.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        groups = ["tt", "ss", "ff", "fs", "sf"]
        for v, mark, offset, color in ((1.1, "o", -0.12, colors[0]), (1.2, "s", 0.12, colors[1])):
            selected = [r for r in rows if float(r["supply_V"]) == v]
            axs[1, 1].scatter(
                [groups.index(r["corner"]) + offset for r in selected],
                [max(float(r[k + "_settle_ns"]) for k in ("rise", "fall")) for r in selected],
                s=25,
                marker=mark,
                color=color,
                alpha=0.77,
                label=f"{v} V",
            )
        axs[1, 1].axhline(10, ls="--", lw=1, color="#333", label="10 ns limit")
        axs[1, 1].set(
            xticks=range(5),
            xticklabels=[g.upper() for g in groups],
            ylabel="Slower 0.5% settling edge (ns)",
            xlabel="Process stress assumption",
        )
        axs[1, 1].legend(frameon=False, ncols=3, fontsize=8)
        for ax in axs.flat:
            ax.grid(alpha=0.22)
            ax.spines[["top", "right"]].set_visible(False)
        fig.savefig(path / "performance.pdf")
        plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    plot(p.parse_args().output)
