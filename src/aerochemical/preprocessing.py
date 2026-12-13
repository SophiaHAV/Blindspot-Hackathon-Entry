"""Lossless export plus explicitly named inspection features for DTU v1."""

from pathlib import Path

import numpy as np
import pandas as pd

from .acquisition import DOI
from .validation import Dataset

# Vinther et al. §3.3 discusses Ex/Em 255/340 nm. 340.4 is the nearest
# emission in this release. Index those actual coordinates without interpolation.
EX_NM, EM_NM = 255.0, 340.4
TRIO = ["SulfanilicAcid", "Sulfanilamide", "Sulfaguanidine"]


def at_wavelength(data: Dataset, excitation_nm: float, emission_nm: float) -> np.ndarray:
    """Return all samples at an exact measured coordinate."""
    x = np.flatnonzero(data.excitation_nm == excitation_nm)
    y = np.flatnonzero(data.emission_nm == emission_nm)
    if len(x) != 1 or len(y) != 1:
        raise ValueError("Select one measured excitation and emission, in nm")
    return data.intensity[:, y[0], x[0]]


def sample_table(data: Dataset) -> pd.DataFrame:
    """Keep physical quantities separate from grouping hints and quality counts."""
    result = data.metadata[["sensor_mV"]].copy()
    result.insert(0, "source_member", data.members)
    result["dp_prefix"] = result.index.str.extract(r"^(DP[0-9]+)", expand=False)
    result["eem_missing_cells"] = np.isnan(data.intensity).sum(axis=(1, 2))
    result["eem_zero_cells"] = (data.intensity == 0).sum(axis=(1, 2))
    result["eem_negative_cells"] = (data.intensity < 0).sum(axis=(1, 2))
    result["reported_analytes"] = data.metadata[list(data.analytes)].count(axis=1)
    result["ex255_em340p4_RU"] = at_wavelength(data, EX_NM, EM_NM)
    # Requiring all three components avoids silently treating a blank as zero.
    result["complete_trio_sum_ug_L"] = data.metadata[TRIO].sum(axis=1, min_count=len(TRIO))
    return result


def concentration_table(data: Dataset) -> pd.DataFrame:
    """One row per sample × analyte, including blanks and numeric zeros."""
    result = data.metadata[list(data.analytes)].reset_index().melt(
        id_vars="sample_id", var_name="analyte", value_name="value"
    )
    result["unit"] = data.concentration_unit
    result["status"] = np.where(result.value.isna(), "blank", "numeric")
    return result


def export(data: Dataset, samples: pd.DataFrame, concentrations: pd.DataFrame,
           directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        directory / "eems.npz", sample_id=data.metadata.index.to_numpy(dtype=str),
        excitation_nm=data.excitation_nm, emission_nm=data.emission_nm,
        intensity=data.intensity, intensity_unit=data.intensity_unit,
        dimensions=["sample", "emission", "excitation"], source_doi=DOI,
    )
    samples.to_csv(directory / "samples.csv", lineterminator="\n")
    concentrations.to_csv(directory / "concentrations.csv", index=False, lineterminator="\n")
    missing = pd.DataFrame(np.isnan(data.intensity).sum(axis=0),
                           index=data.emission_nm, columns=data.excitation_nm)
    missing.to_csv(directory / "missing_counts.csv", index_label="emission_nm", lineterminator="\n")
