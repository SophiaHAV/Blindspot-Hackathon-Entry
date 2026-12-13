"""Offline integration and regression checks against the unmodified DTU v1 files."""

from hashlib import sha256
import json
from pathlib import Path
from shutil import copytree
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

from aerochemical.acquisition import FILES, RELEASE
from aerochemical.ingestion import load_dtu
from aerochemical.pipeline import run
from aerochemical.preprocessing import (
    at_wavelength, concentration_table, export, sample_table,
)
from aerochemical.quality import summarize

RAW = Path(__file__).resolve().parents[1] / "data/raw" / RELEASE


@pytest.fixture(scope="module")
def study():
    return load_dtu(RAW)


def test_release_structure_and_counts(study):
    assert study.intensity.shape == (140, 82, 71)
    np.testing.assert_array_equal(study.excitation_nm, np.arange(240, 451, 3))
    np.testing.assert_array_equal(study.emission_nm[[0, -1]], [330.7, 598.7])
    assert study.metadata.sensor_mV.count() == 80
    assert study.metadata.loc["DP44d120s1", "sensor_mV"] == -8
    assert study.metadata.loc["DP10d80s02", "SulfanilicAcid"] == 9957.6


def test_no_interpolation_and_no_partial_sums(study):
    with pytest.raises(ValueError, match="measured"):
        at_wavelength(study, 255, 340)
    samples = sample_table(study)
    assert samples.loc["DP10d112s02", "ex255_em340p4_RU"] == 90.9513614838165
    assert samples.loc["DP10d112s02", "complete_trio_sum_ug_L"] == pytest.approx(5384)
    assert np.isnan(samples.loc["DP19D117S05", "complete_trio_sum_ug_L"])
    assert samples.complete_trio_sum_ug_L.count() == 78
    assert samples.dp_prefix.nunique() == 46


def test_blank_and_zero_are_distinct(study):
    chem = concentration_table(study).set_index(["sample_id", "analyte"])
    assert chem.index.is_unique and len(chem) == 140 * 13
    assert chem["unit"].eq("µg/L").all()
    assert chem.value.count() == 549
    assert chem.value.eq(0).sum() == 3
    assert chem.loc[("DP2D200S3", "Nikethamide"), "value"] == 0
    assert chem.loc[("DP2D200S3", "Nikethamide"), "status"] == "numeric"
    assert chem.loc[("DP2D200S3", "Sulfapyridine"), "status"] == "blank"


def test_audit_matches_release(study):
    report = summarize(study, sample_table(study))
    assert report["chemistry"]["any_numeric"] == 121
    assert report["chemistry"]["values_below_0p2"] == 32
    assert report["chemistry"]["analytes"]["Sulfacetamide"]["median"] is None
    assert report["pairing"]["identical_matrix_groups"] == []
    assert report["eem"]["missing"] == 140939
    assert report["eem"]["zero"] == 82464
    assert report["eem"]["negative"] == 3155
    assert report["eem"]["always_missing_coordinates"] == 940
    assert report["eem"]["always_zero_coordinates"] == 589
    assert report["inspection"]["paired_trios"] == 78
    full = report["inspection"]["signal_RU_complete_trio"]
    partial = report["inspection"]["signal_RU_incomplete_trio"]
    assert full["numeric"] == 78 and partial["numeric"] == 62
    assert full["median"] == pytest.approx(36.456587)
    assert partial["median"] == pytest.approx(0.198152, abs=1e-6)
    json.dumps(report, allow_nan=False)


def test_run_preserves_every_matrix_and_table_entry(tmp_path):
    source = tmp_path / "data/raw" / RELEASE
    copytree(RAW, source)
    report = run(tmp_path)
    for filename, (_, digest) in FILES.items():
        assert sha256((source / filename).read_bytes()).hexdigest() == digest

    out = tmp_path / "data/processed" / RELEASE
    samples = pd.read_csv(out / "samples.csv").set_index("sample_id")
    with np.load(out / "eems.npz", allow_pickle=False) as cube, ZipFile(source / "a_eems.zip") as archive:
        assert cube["dimensions"].tolist() == ["sample", "emission", "excitation"]
        assert cube["intensity_unit"].item() == "R.U."
        assert samples.index.tolist() == cube["sample_id"].tolist()
        z = cube["intensity"]
        for i, (key, row) in enumerate(samples.iterrows()):
            assert row.source_member == f"processed/{key}.csv"
            # Independent parser, retaining full numeric precision.
            original = pd.read_csv(archive.open(row.source_member), header=None,
                                   float_precision="round_trip").to_numpy()
            np.testing.assert_array_equal(cube["excitation_nm"], original[0, 1:])
            np.testing.assert_array_equal(cube["emission_nm"], original[1:, 0])
            np.testing.assert_array_equal(z[i], original[1:, 1:])
        counts = pd.read_csv(out / "missing_counts.csv", index_col=0)
        np.testing.assert_array_equal(counts.to_numpy(), np.isnan(z).sum(axis=0))

    sheet = pd.read_excel(source / "b_metadata.ods", engine="odf", index_col=0).loc[samples.index]
    np.testing.assert_array_equal(samples.sensor_mV, sheet.iloc[:, 0])
    long = pd.read_csv(out / "concentrations.csv")
    wide = long.pivot(index="sample_id", columns="analyte", values="value")
    for label in sheet.columns[1:]:
        np.testing.assert_array_equal(wide.loc[samples.index, label.removesuffix(" (µg/L)")], sheet[label])

    results = tmp_path / "results"
    assert json.loads((results / "quality.json").read_text(encoding="utf-8")) == report
    assert (results / "quality.md").is_file()
    figures = list((results / "figures").glob("*.png"))
    assert len(figures) == 7
    assert all(f.read_bytes().startswith(b"\x89PNG") for f in figures)


def test_same_inputs_reproduce_scientific_outputs(tmp_path):
    def process(destination):
        d = load_dtu(RAW)
        samples = sample_table(d)
        export(d, samples, concentration_table(d), destination)
        return summarize(d, samples)

    first, second = tmp_path / "first", tmp_path / "second"
    assert process(first) == process(second)
    for path in first.iterdir():
        assert path.read_bytes() == (second / path.name).read_bytes()
