"""Read one exact coordinate and its associated chemistry from the Stage 1 exports."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from aerochemical.acquisition import RELEASE


def inspect(directory: Path, sample_id: str, excitation: float, emission: float) -> str:
    with np.load(directory / "eems.npz", allow_pickle=False) as cube:
        # Index.get_loc raises KeyError instead of guessing a nearby measurement.
        row = pd.Index(cube["sample_id"]).get_loc(sample_id)
        ex = pd.Index(cube["excitation_nm"]).get_loc(excitation)
        em = pd.Index(cube["emission_nm"]).get_loc(emission)
        value = cube["intensity"][row, em, ex]
        reading = "missing" if np.isnan(value) else f"{value:.8g} {cube['intensity_unit'].item()}"
    table = pd.read_csv(directory / "concentrations.csv")
    chem = table.loc[table.sample_id == sample_id, ["analyte", "value", "unit"]]
    if chem.empty or chem.analyte.duplicated().any():
        raise ValueError("Missing or duplicated chemistry records. Rerun the pipeline.")
    return (f"{sample_id} | Ex {excitation:g} nm | Em {emission:g} nm | {reading}\n"
            + chem.to_string(index=False, na_rep="blank"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample_id")
    parser.add_argument("--excitation", type=float, default=255, help="Exact excitation in nm")
    parser.add_argument("--emission", type=float, default=340.4, help="Exact emission in nm")
    args = parser.parse_args()
    try:
        print(inspect(Path("data/processed") / RELEASE, args.sample_id, args.excitation, args.emission))
    except KeyError as exc:
        parser.error(f"{exc} is absent. Check the ID and use exact measured wavelengths.")
    except FileNotFoundError:
        parser.error("Run python -m aerochemical from the project directory first.")
