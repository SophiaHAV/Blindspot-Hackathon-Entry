"""Run the complete Stage 1 workflow on the pinned DTU release."""

from pathlib import Path

from .acquisition import RELEASE
from .ingestion import load_dtu
from .preprocessing import concentration_table, export, sample_table
from .quality import summarize, write_report
from .visualization import plot_all


def run(root: Path, *, download: bool = False) -> dict:
    root = Path(root)
    data = load_dtu(root / "data/raw" / RELEASE, download=download)
    samples = sample_table(data)
    concentrations = concentration_table(data)
    report = summarize(data, samples)
    export(data, samples, concentrations, root / "data/processed" / RELEASE)
    write_report(report, root / "results")
    plot_all(data, samples, root / "results/figures")
    return report
