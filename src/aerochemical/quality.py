"""Reproducible quality summaries of the checked DTU data, with no imputation."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .acquisition import DOI, FILES
from .preprocessing import EX_NM, EM_NM, TRIO
from .validation import Dataset


def describe(values: pd.Series) -> dict:
    present = values.dropna()
    count = len(present)
    return {
        "numeric": count, "blank": len(values) - count,
        "zero": int(present.eq(0).sum()),
        "min": float(present.min()) if count else None,
        "median": float(present.median()) if count else None,
        "max": float(present.max()) if count else None,
    }


def summarize(data: Dataset, samples: pd.DataFrame) -> dict:
    intensity = data.intensity
    metadata = data.metadata
    chem = metadata[list(data.analytes)]
    has_chemistry = chem.notna().any(axis=1)
    numeric_count = int(chem.count().sum())
    missing = np.isnan(intensity)
    signatures = defaultdict(list)
    for sample_id, matrix in zip(metadata.index, intensity):
        signatures[sha256(matrix.tobytes()).hexdigest()].append(sample_id)
    groups = samples.dp_prefix.value_counts()
    complete = samples.complete_trio_sum_ug_L.notna()
    signal = samples.ex255_em340p4_RU
    return {
        "source_doi": DOI,
        "sha256": {name: entry[1] for name, entry in FILES.items()},
        "pairing": {
            # align() rejects duplicate and unmatched IDs before this report runs.
            "exact_matches": len(samples), "duplicate_ids": 0, "unmatched_ids": 0,
            "identical_matrix_groups": [ids for ids in signatures.values() if len(ids) > 1],
            "dp_prefix_sizes": {k: int(v) for k, v in groups.sort_index().items()},
            "repeated_prefixes": int((groups > 1).sum()),
            "caution": "ID prefixes are provisional. Physical identity and independence are unverified.",
        },
        "eem": {
            "shape_sample_emission_excitation": list(intensity.shape),
            "excitation_nm": data.excitation_nm.tolist(), "emission_nm": data.emission_nm.tolist(),
            "intensity_unit": data.intensity_unit, "cells": intensity.size,
            "finite": int(np.isfinite(intensity).sum()), "missing": int(missing.sum()),
            "missing_pct": float(100 * missing.mean()), "negative": int((intensity < 0).sum()),
            "zero": int((intensity == 0).sum()), "min": float(np.nanmin(intensity)), "max": float(np.nanmax(intensity)),
            "always_missing_coordinates": int(missing.all(axis=0).sum()),
            "always_zero_coordinates": int((intensity == 0).all(axis=0).sum()),
            "fully_missing_emission_rows": int(missing.all(axis=2).sum()),
            "fully_missing_excitation_columns": int(missing.all(axis=1).sum()),
        },
        "sensor_mV": {
            **describe(metadata.sensor_mV), "negative_ids": metadata.index[metadata.sensor_mV < 0].tolist(),
            "above_2000_mV_ids": metadata.index[metadata.sensor_mV > 2000].tolist(),
        },
        "chemistry": {
            "unit": data.concentration_unit,
            "any_numeric": int(has_chemistry.sum()),
            "no_numeric_ids": metadata.index[~has_chemistry].tolist(),
            "cells": chem.size, "numeric": numeric_count,
            "blank": chem.size - numeric_count, "zero": int(chem.eq(0).sum().sum()),
            "values_below_0p2": int(chem.lt(0.2).sum().sum()),
            "paper_sulfonamide_method_limit_range_ug_L": [0.2, 0.5],
            "analyte_specific_limits": None, "blank_meanings": None, "per_value_uncertainty": None,
            "analytes": {name: describe(chem[name]) for name in data.analytes},
        },
        "inspection": {
            "excitation_nm": EX_NM, "emission_nm": EM_NM,
            "signal_RU_complete_trio": describe(signal[complete]),
            "signal_RU_incomplete_trio": describe(signal[~complete]),
            "trio": TRIO, "complete_trios": int(complete.sum()),
            "paired_trios": int((complete & signal.notna()).sum()),
        },
    }


def markdown(report: dict) -> str:
    pairing = report["pairing"]
    eem = report["eem"]
    sensor = report["sensor_mV"]
    chemistry = report["chemistry"]
    inspection = report["inspection"]
    excitation = eem["excitation_nm"]
    emission = eem["emission_nm"]
    groups = pairing["dp_prefix_sizes"]
    full = inspection["signal_RU_complete_trio"]
    partial = inspection["signal_RU_incomplete_trio"]
    lines = [
        "# DTU groundwater · quality report", "",
        f"Data from [Vinther et al., DTU v1](https://doi.org/{report['source_doi']}) · "
        "[attribution and source files](../data/DATA_SOURCES.md) · [full audit](quality.json)",
        "",
        f"**{pairing['exact_matches']} exact ID matches** passed the one-to-one join. "
        f"{chemistry['any_numeric']} have at least one reported concentration. "
        f"{len(chemistry['no_numeric_ids'])} have no numeric chemistry.",
        "",
        "## Identity and dependence", "",
        f"- No duplicate or unmatched IDs passed validation. "
        f"{len(pairing['identical_matrix_groups'])} groups of byte-identical matrices.",
        f"- {len(groups)} distinct DP prefixes, {pairing['repeated_prefixes']} repeated. "
        "Shared prefixes suggest dependence within one plume. Their physical meaning needs verification.",
        "- The paper discusses six discordant observations and possible mislabeling. "
        "All IDs and observations are retained. No corrected crosswalk was available.",
        "",
        "## Laboratory EEMs", "",
        f"- {len(emission)} emission rows ({emission[0]:g}–{emission[-1]:g} nm) × "
        f"{len(excitation)} excitation columns ({excitation[0]:g}–{excitation[-1]:g} nm). "
        "Grids are identical across files.",
        f"- {eem['missing']:,} / {eem['cells']:,} cells missing ({eem['missing_pct']:.2f}%). "
        f"{eem['always_missing_coordinates']:,} wavelength pairs are missing throughout.",
        f"- {eem['finite']:,} finite cells. Range {eem['min']:.6g} to {eem['max']:.6g} R.U. "
        f"Includes {eem['negative']:,} negatives and {eem['zero']:,} zeros. "
        f"{eem['always_zero_coordinates']} wavelength pairs are always zero.",
        "- The source authors removed scatter. Individual reasons for missing cells and "
        "structured zeros are unknown. No replacement, clipping or rescaling was applied.",
        "",
        "## Field sensor and laboratory chemistry", "",
        f"Sensor readings span {sensor['min']:g} to {sensor['max']:g} mV "
        f"({sensor['numeric']} numeric, {sensor['blank']} blank). {len(sensor['negative_ids'])} negative "
        f"and {len(sensor['above_2000_mV_ids'])} above 2,000 mV. Check baseline and sensor linearity "
        "before quantitative use.", "",
        f"Of {chemistry['cells']:,} concentration cells, {chemistry['numeric']} are numeric, "
        f"including {chemistry['zero']} zeros. {chemistry['blank']:,} are blank. "
        f"{chemistry['values_below_0p2']} entries across analytes fall below 0.2 µg/L. "
        "The paper gives a sulfonamide method range of 0.2–0.5 µg/L. "
        "No per-analyte threshold, uncertainty or censoring rule was inferred.", "",
        "| Analyte as supplied | Numeric | Blank | Zero | Min (µg/L) | Median (µg/L) | Max (µg/L) |",
        "|:---|---:|---:|---:|---:|---:|---:|",
    ]
    fields = ("numeric", "blank", "zero", "min", "median", "max")
    for name, values in chemistry["analytes"].items():
        cells = []
        for field in fields:
            value = values[field]
            cells.append("—" if value is None else f"{value:g}")
        lines.append("| " + " | ".join([name, *cells]) + " |")
    lines.extend([
        "", "Medians use reported values only. A dash means there were none.", "",
        "## Exploratory comparison", "",
        f"{inspection['paired_trios']} observations have numeric sulfanilic acid, sulfanilamide and sulfaguanidine values and a finite "
        f"measurement at excitation {EX_NM:g} nm and emission {EM_NM:g} nm. "
        "The sum is defined only for those complete rows.", "",
        f"Median fluorescence here is **{full['median']:.2f} R.U.** for the "
        f"{full['numeric']} rows with all three values and **{partial['median']:.2f} R.U.** for the "
        f"{partial['numeric']} others. See the [coverage comparison](figures/07_coverage.png). "
        "Selecting complete rows changes the observed signal distribution. "
        "The source does not establish the reason for missing chemistry. "
        "No independent validation, detection threshold or causal interpretation follows.", "",
        "See [methods](../docs/methodology.md) and [limitations](../docs/limitations.md).",
    ])
    return "\n".join(lines) + "\n"


def write_report(report: dict, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "quality.json").write_text(
        json.dumps(report, allow_nan=False, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (directory / "quality.md").write_text(markdown(report), encoding="utf-8")
