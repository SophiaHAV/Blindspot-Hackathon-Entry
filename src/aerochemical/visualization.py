"""Descriptive figures for DTU v1. Display scaling never changes the exported measurements."""

from pathlib import Path

import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

from .validation import Dataset

INK, MUTED, GRID = "#132e46", "#415b70", "#d9e2e8"
TEAL, RUST, BLUE = "#00786e", "#bb4b23", "#3658a5"
GAP = "#ced6dc"


def page(number, title, subtitle):
    fig = Figure(figsize=(12, 6.8), facecolor="white")
    fig.text(.062, .936, f"AEROCHEMICAL     /     {number:02}     •     GRINDSTED GROUNDWATER",
             fontsize=10, weight="bold", color=TEAL)
    fig.text(.062, .866, title, fontsize=21, weight="bold", color=INK)
    fig.text(.062, .815, subtitle, fontsize=11, color=MUTED)
    return fig


def finish(fig, directory, name, note):
    fig.add_artist(Line2D([.062, .94], [.114, .114], color=GRID, lw=1, transform=fig.transFigure))
    fig.text(.062, .073, note, fontsize=10, color=INK)
    fig.text(.062, .035, "Vinther et al.  •  DTU v1  •  doi.org/10.11583/dtu.28106633.v1  •  CC BY 4.0"
             "     |     Author-processed experimental data", fontsize=9, color=MUTED)
    fig.savefig(directory / name, dpi=155, metadata={"Software": "AeroChemical"})


def grid(ax, direction="both"):
    ax.set_axisbelow(True)
    ax.grid(axis=direction, color=GRID, lw=.7)


def heatmaps(d: Dataset, directory: Path):
    fig = page(1, "Fluorescence across two wavelength axes",
               "The first two sample IDs in sorted filename order share a DP prefix. Both panels use the same color scale.")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.126, right=.83, bottom=.23, top=.725, wspace=.22)
    pair = d.intensity[:2]
    norm = mpl.colors.SymLogNorm(linthresh=.01, vmin=-1, vmax=250)
    cmap = mpl.colormaps["viridis"].with_extremes(bad=GAP)
    for i, ax in enumerate(axes):
        mesh = ax.pcolormesh(d.excitation_nm, d.emission_nm, pair[i],
                             shading="nearest", norm=norm, cmap=cmap)
        ax.set(title=d.metadata.index[i], xlabel="Excitation (nm)")
        if i == 0:
            ax.set_ylabel("Emission (nm)")
    cb = fig.colorbar(mesh, cax=fig.add_axes([.86, .23, .018, .495]))
    cb.set_ticks([-1, -.1, -.01, 0, .01, .1, 1, 10, 100, 250],
                 labels=["−1", "−0.1", "−0.01", "0", "0.01", "0.1", "1", "10", "100", "250"])
    cb.set_label("Fluorescence (R.U.)")
    fig.legend(handles=[Patch(color=GAP, label="Missing")], frameon=False,
               loc="center", bbox_to_anchor=(.896, .765))
    finish(fig, directory, "01_eems.png",
           "Color scale is linear within ±0.01 Raman units and logarithmic outside. Each tile represents one measured grid position.")


def spectra(d: Dataset, directory: Path):
    fig = page(2, "Emission profiles at two excitation wavelengths",
               "Each line follows one column of a laboratory EEM. The two panels have different vertical ranges.")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.099, right=.945, bottom=.235, top=.665, wspace=.275)
    for ax, ex in zip(axes, (255, 345)):
        col = np.flatnonzero(d.excitation_nm == ex)[0]
        for i, (color, style) in enumerate([(TEAL, "-"), (RUST, "--")]):
            ax.plot(d.emission_nm, d.intensity[i, :, col], style, marker=".", ms=4,
                    lw=1.8, label=d.metadata.index[i], color=color)
        ax.set(xlabel="Emission (nm)", ylabel="Fluorescence (R.U.)", title=f"Excitation at {ex} nm")
        ax.set_xlim(d.emission_nm[[0, -1]])
        grid(ax)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="center",
               bbox_to_anchor=(.50, .752), ncol=2, frameon=False)
    finish(fig, directory, "02_emission.png",
           "Dots are measured values. Lines connect adjacent finite cells for readability. A gap means the source reports no value.")


def intensity_distribution(d: Dataset, directory: Path):
    fig = page(3, "How fluorescence intensity is distributed",
               "One curve counts cells. The other counts sample medians. Zeros and negative values are retained.")
    ax = fig.add_axes([.116, .24, .805, .50])
    finite = d.intensity[np.isfinite(d.intensity)]
    medians = np.nanmedian(d.intensity, axis=(1, 2))
    for values, label, color, style in [
        (finite, "All finite EEM cells", TEAL, "-"), (medians, "One median per sample", RUST, "--")
    ]:
        unique, counts = np.unique(values, return_counts=True)
        ax.step(unique, 100 * counts.cumsum() / len(values), where="post",
                color=color, lw=2.2, ls=style, label=f"{label}  (n = {len(values):,})")
    ax.set_xscale("symlog", linthresh=.01)
    ax.set(ylim=(-1, 102), xlabel="Fluorescence (R.U.)", ylabel="At or below this intensity (%)")
    ax.set_xticks([-1, -.1, -.01, 0, .01, .1, 1, 10, 100], labels=["−1", "−0.1", "−0.01", "0", "0.01", "0.1", "1", "10", "100"])
    grid(ax)
    ax.legend(loc="upper left", frameon=False)
    finish(fig, directory, "03_intensity.png",
           "Horizontal scale is linear within ±0.01 R.U. and logarithmic outside. Cells in the same sample are dependent.")


def missingness(d: Dataset, directory: Path):
    fig = page(4, "Where measurements are missing",
               "Left, the percentage of EEMs missing each wavelength pair. Right, the number of blank cells in each spreadsheet field.")
    heat = fig.add_axes([.098, .235, .296, .48])
    mesh = heat.pcolormesh(d.excitation_nm, d.emission_nm, 100 * np.isnan(d.intensity).mean(axis=0),
                            shading="nearest", cmap="magma_r", vmin=0, vmax=100)
    heat.set(xlabel="Excitation (nm)", ylabel="Emission (nm)", title="EEM coverage gaps")
    cb = fig.colorbar(mesh, cax=fig.add_axes([.413, .235, .014, .48]), format="%.0f%%")
    cb.ax.tick_params(labelsize=9)
    bars = fig.add_axes([.63, .235, .283, .48])
    blank = d.metadata.isna().sum().sort_values(kind="stable")
    labels = ["Field sensor" if name == "sensor_mV" else name for name in blank.index]
    patches = bars.barh(labels, blank, height=.63, color=[RUST if n == len(d.metadata) else TEAL for n in blank])
    bars.bar_label(patches, padding=4, fontsize=9, color=INK)
    bars.invert_yaxis()
    bars.set(title="Spreadsheet gaps", xlim=(0, len(d.metadata) * 1.13),
             xlabel=f"Blank entries out of {len(d.metadata)} samples")
    bars.tick_params(axis="y", labelsize=9, length=0)
    grid(bars, "x")
    finish(fig, directory, "04_missingness.png",
           "Orange marks fields with no numeric observations. The release does not specify why each cell is blank. A numeric zero counts as present.")


def concentrations(d: Dataset, directory: Path):
    fig = page(5, "Reported concentrations by compound",
               "Numeric measurements only. Each row shows one analyte, ordered by the number of available values.")
    ax = fig.add_axes([.249, .24, .67, .45])
    chem = d.metadata[list(d.analytes)]
    order = chem.count().sort_values(ascending=False, kind="stable")
    labels = []
    for name, count in order[order > 0].items():
        y = len(labels)
        labels.append(f"{name}  ({count})")
        vals = chem[name].dropna()
        low, q1, mid, q3, high = np.percentile(vals, [0, 25, 50, 75, 100])
        ax.plot([low, high], [y, y], "|-", color=MUTED, ms=9, lw=1.3)
        ax.plot([q1, q3], [y, y], color=TEAL, lw=8, solid_capstyle="butt")
        ax.scatter(mid, y, s=54, color=RUST, edgecolors="white", zorder=4)
    ax.set_yticks(range(len(labels)), labels=labels)
    ax.set_ylim(len(labels) - .5, -.5)
    ax.set_xscale("symlog", linthresh=.1)
    ax.set_xlim(-.035, 20000)
    ax.minorticks_off()
    ax.set_xticks([0, .1, 1, 10, 100, 1000, 10000], labels=["0", "0.1", "1", "10", "100", "1,000", "10,000"])
    ax.set_xlabel("Concentration (µg/L)")
    grid(ax, "x")
    fig.legend(handles=[
        Line2D([], [], color=MUTED, label="Minimum to maximum"),
        Line2D([], [], color=TEAL, lw=7, label="Middle 50%"),
        Line2D([], [], marker="o", ls="", color=RUST, label="Median")],
        loc="center", bbox_to_anchor=(.55, .75), ncol=3, frameon=False)
    finish(fig, directory, "05_concentrations.png",
           "Counts in parentheses. Three entirely blank fields are omitted. The axis is linear to 0.1 µg/L and logarithmic above it.")


def associations(d: Dataset, samples: pd.DataFrame, directory: Path):
    fig = page(6, "Laboratory fluorescence and measured concentrations",
               "Exploratory pairs from the same plume at excitation 255 nm and emission 340.4 nm. No model was fitted.")
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.103, right=.95, bottom=.24, top=.70, wspace=.25)
    signal = samples.ex255_em340p4_RU
    for ax, chem, name, color in [
        (axes[0], d.metadata.SulfanilicAcid, "Sulfanilic acid", TEAL),
        (axes[1], samples.complete_trio_sum_ug_L, "Three-compound sum", BLUE),
    ]:
        valid = signal.notna() & chem.notna()
        ax.scatter(chem[valid], signal[valid], color=color, alpha=.72, s=34, edgecolors="white", linewidth=.5)
        ax.set(title=f"{name}  ·  {valid.sum()} pairs", xlabel=f"{name} (µg/L)",
               ylabel="Fluorescence (R.U.)")
        grid(ax)
    finish(fig, directory, "06_exploratory_pairs.png",
           "The sum requires sulfanilic acid, sulfanilamide and sulfaguanidine. Missing values can bias this subset. Association cannot establish specificity.")


def coverage(samples: pd.DataFrame, directory: Path):
    """Compare the same measured cell in complete and incomplete chemistry records."""
    fig = page(7, "Stronger signals when all three values are reported",
               "At 255 nm excitation and 340.4 nm emission, the EEM value is available for every sample.")
    ax = fig.add_axes([.11, .24, .555, .49])
    complete = samples.complete_trio_sum_ug_L.notna()
    for i, (mask, name, color, style) in enumerate([
        (complete, "All three values", TEAL, "-"),
        (~complete, "At least one blank", RUST, "--"),
    ]):
        vals = np.sort(samples.loc[mask, "ex255_em340p4_RU"].to_numpy())
        q = 100 * np.arange(1, len(vals) + 1) / len(vals)
        ax.step(vals, q, where="post", color=color, lw=2.2, ls=style)
        median = np.median(vals)
        ax.scatter(median, 50, color=color, edgecolors="white", s=85, zorder=3)
        top = .655 - .21 * i
        fig.add_artist(Line2D([.706, .749], [top, top], color=color, ls=style,
                              transform=fig.transFigure, lw=2.2))
        fig.text(.76, top, name, va="center", weight="bold", color=color, fontsize=12)
        fig.text(.706, top - .052, f"{len(vals)} samples", fontsize=11, color=MUTED)
        fig.text(.706, top - .102, f"Median {median:.2f} R.U.", fontsize=13, weight="bold")
    ax.set_xscale("log")
    ax.set_xticks([.01, .1, 1, 10, 100], labels=["0.01", "0.1", "1", "10", "100"])
    ax.set(ylim=(-1, 102), xlabel="Fluorescence (R.U., log scale)",
           ylabel="Group at or below this intensity (%)")
    ax.set_yticks([0, 25, 50, 75, 100])
    grid(ax)
    finish(fig, directory, "07_coverage.png",
           "Groups reflect reporting of sulfanilic acid, sulfanilamide and sulfaguanidine. Dots mark medians. Reasons for blanks are unknown.")


def plot_all(data: Dataset, samples: pd.DataFrame, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    style = {"font.family": "DejaVu Sans", "font.size": 11, "axes.labelpad": 8,
             "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
             "axes.labelcolor": INK, "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED,
             "axes.titleweight": "bold", "axes.titlepad": 12, "axes.titlesize": 12,
             "xtick.labelsize": 10, "ytick.labelsize": 10}
    with mpl.rc_context(style):
        for display in (heatmaps, spectra, intensity_distribution, missingness, concentrations):
            display(data, directory)
        associations(data, samples, directory)
        coverage(samples, directory)
