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
    return {
        "numeric": len(present), "blank": len(values) - len(present),
        "zero": int(present.eq(0).sum()),
        "min": float(present.min()) if len(present) else None,
        "median": float(present.median()) if len(present) else None,
        "max": float(present.max()) if len(present) else None,
    }


def summarize(data: Dataset, samples: pd.DataFrame) -> dict:
    z = data.intensity
    m = data.metadata
    chem = m[list(data.analytes)]
    missing = np.isnan(z)
    signatures = defaultdict(list)
    for sample_id, matrix in zip(m.index, z):
        signatures[sha256(matrix.tobytes()).hexdigest()].append(sample_id)
    groups = samples.dp_prefix.value_counts()
    complete = samples.complete_trio_sum_ug_L.notna()
    signal = samples.ex255_em340p4_RU
    return {
        "source_doi": DOI,
        "sha256": {name: entry[1] for name, entry in FILES.items()},
        "pairing": {
            "exact_matches": len(samples), "duplicate_ids": 0, "unmatched_ids": 0,
            "identical_matrix_groups": [ids for ids in signatures.values() if len(ids) > 1],
            "dp_prefix_sizes": {k: int(v) for k, v in groups.sort_index().items()},
            "repeated_prefixes": int((groups > 1).sum()),
            "caution": "ID prefixes are provisional. Physical identity and independence are unverified.",
        },
        "eem": {
            "shape_sample_emission_excitation": list(z.shape),
            "excitation_nm": data.excitation_nm.tolist(), "emission_nm": data.emission_nm.tolist(),
            "intensity_unit": data.intensity_unit, "cells": z.size,
            "finite": int(np.isfinite(z).sum()), "missing": int(missing.sum()),
            "missing_pct": float(100 * missing.mean()), "negative": int((z < 0).sum()),
            "zero": int((z == 0).sum()), "min": float(np.nanmin(z)), "max": float(np.nanmax(z)),
            "always_missing_coordinates": int(missing.all(axis=0).sum()),
            "always_zero_coordinates": int((z == 0).all(axis=0).sum()),
            "fully_missing_emission_rows": int(missing.all(axis=2).sum()),
            "fully_missing_excitation_columns": int(missing.all(axis=1).sum()),
        },
        "sensor_mV": {
            **describe(m.sensor_mV), "negative_ids": m.index[m.sensor_mV < 0].tolist(),
            "above_2000_mV_ids": m.index[m.sensor_mV > 2000].tolist(),
        },
        "chemistry": {
            "unit": data.concentration_unit,
            "any_numeric": int(chem.notna().any(axis=1).sum()),
            "no_numeric_ids": m.index[chem.isna().all(axis=1)].tolist(),
            "cells": chem.size, "numeric": int(chem.count().sum()),
            "blank": int(chem.isna().sum().sum()), "zero": int(chem.eq(0).sum().sum()),
            "values_below_0p2": int(chem.lt(0.2).sum().sum()),
            "paper_sulfonamide_method_limit_range_ug_L": [0.2, 0.5],
            "analyte_specific_limits": None, "blank_meanings": None, "per_value_uncertainty": None,
            "analytes": {name: describe(chem[name]) for name in data.analytes},
        },
        "inspection": {
            "excitation_nm": EX_NM, "emission_nm": EM_NM,
            "signal_RU_complete_trio": describe(signal[complete]),
            "signal_RU_incomplete_trio": describe(signal[~complete]),
            "trio": TRIO, "complete_trios": int(samples.complete_trio_sum_ug_L.count()),
            "paired_trios": int(samples[["ex255_em340p4_RU", "complete_trio_sum_ug_L"]].dropna().shape[0]),
        },
    }


def markdown(report: dict) -> str:
    p, e = report["pairing"], report["eem"]
    s, c, f = report["sensor_mV"], report["chemistry"], report["inspection"]
    x, y = e["excitation_nm"], e["emission_nm"]
    groups = p["dp_prefix_sizes"]
    full = f["signal_RU_complete_trio"]
    partial = f["signal_RU_incomplete_trio"]
    lines = [
        "# DTU groundwater · quality report", "",
        f"Data from [Vinther et al., DTU v1](https://doi.org/{report['source_doi']}) · "
        "[attribution and source files](../data/DATA_SOURCES.md) · [full audit](quality.json)",
        "",
        f"**{p['exact_matches']} exact ID matches** passed the one-to-one join. "
        f"{c['any_numeric']} have at least one reported concentration. "
        f"{len(c['no_numeric_ids'])} have no numeric chemistry.",
        "",
        "## Identity and dependence", "",
        f"- No duplicate or unmatched IDs passed validation. "
        f"{len(p['identical_matrix_groups'])} groups of byte-identical matrices.",
        f"- {len(groups)} distinct DP prefixes, {p['repeated_prefixes']} repeated. "
        "Shared prefixes suggest dependence within one plume. Their physical meaning needs verification.",
        "- The paper discusses six discordant observations and possible mislabeling. "
        "All IDs and observations are retained. No corrected crosswalk was available.",
        "",
        "## Laboratory EEMs", "",
        f"- {len(y)} emission rows ({y[0]:g}–{y[-1]:g} nm) × {len(x)} excitation columns "
        f"({x[0]:g}–{x[-1]:g} nm). Grids are identical across files.",
        f"- {e['missing']:,} / {e['cells']:,} cells missing ({e['missing_pct']:.2f}%). "
        f"{e['always_missing_coordinates']:,} wavelength pairs are missing throughout.",
        f"- {e['finite']:,} finite cells. Range {e['min']:.6g} to {e['max']:.6g} R.U. "
        f"Includes {e['negative']:,} negatives and {e['zero']:,} zeros. "
        f"{e['always_zero_coordinates']} wavelength pairs are always zero.",
        "- The source authors removed scatter. Individual reasons for missing cells and "
        "structured zeros are unknown. No replacement, clipping or rescaling was applied.",
        "",
        "## Field sensor and laboratory chemistry", "",
        f"Sensor readings span {s['min']:g} to {s['max']:g} mV "
        f"({s['numeric']} numeric, {s['blank']} blank). {len(s['negative_ids'])} negative "
        f"and {len(s['above_2000_mV_ids'])} above 2,000 mV. Check baseline and sensor linearity "
        "before quantitative use.", "",
        f"Of {c['cells']:,} concentration cells, {c['numeric']} are numeric, "
        f"including {c['zero']} zeros. {c['blank']:,} are blank. "
        f"{c['values_below_0p2']} entries across analytes fall below 0.2 µg/L. "
        "The paper gives a sulfonamide method range of 0.2–0.5 µg/L. "
        "No per-analyte threshold, uncertainty or censoring rule was inferred.", "",
        "| Analyte as supplied | Numeric | Blank | Zero | Min (µg/L) | Median (µg/L) | Max (µg/L) |",
        "|:---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, values in c["analytes"].items():
        cells = ["—" if v is None else f"{v:g}" for v in values.values()]
        lines.append("| " + " | ".join([name, *cells]) + " |")
    lines.extend([
        "", "Medians use reported values only. A dash means there were none.", "",
        "## Exploratory comparison", "",
        f"{f['paired_trios']} observations have numeric sulfanilic acid, sulfanilamide and sulfaguanidine values and a finite "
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
