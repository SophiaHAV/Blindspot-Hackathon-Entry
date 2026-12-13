"""Synthetic fixtures only. These tiny matrices test file handling, not detection."""

from dataclasses import replace
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

from aerochemical import acquisition
from aerochemical.ingestion import ANALYTES, read_archive, read_eem, read_metadata
from aerochemical.validation import align, validate_eem

# Deliberately rectangular so that a transpose cannot pass a shape check.
CSV = b"NaN,250,255,260\n330.5,0,-1,NaN\n340.4,4,5,6\n"


@pytest.fixture
def table():
    data = {"Sample name": ["b", "A"], "Sensor reading (Millivolt)": [-1, None]}
    data.update({f"{name} (µg/L)": [0, None] for name in ANALYTES})
    return pd.DataFrame(data)


def test_zip_ods_join_preserves_order_axes_and_missing_values(tmp_path, table):
    archive = tmp_path / "test.zip"
    with ZipFile(archive, "w") as files:
        files.writestr("folder/b.csv", CSV.replace(b"4,5,6", b"7,8,9"))
        files.writestr("folder/A.csv", CSV)
    path = tmp_path / "test.ods"
    table.to_excel(path, engine="odf", index=False)

    data = align(read_archive(archive), read_metadata(path), ANALYTES, "µg/L")
    assert data.members == ["folder/A.csv", "folder/b.csv"]
    assert list(data.metadata.index) == ["A", "b"]
    np.testing.assert_array_equal(data.excitation_nm, [250, 255, 260])
    np.testing.assert_array_equal(data.emission_nm, [330.5, 340.4])
    assert data.intensity.shape == (2, 2, 3)
    np.testing.assert_array_equal(data.intensity[0], [[0, -1, np.nan], [4, 5, 6]])
    assert data.intensity[1, 1, 1] == 8
    assert data.intensity_unit == "R.U."
    assert data.concentration_unit == "µg/L"
    assert data.metadata.loc["A"].isna().all()
    assert data.metadata.loc["b", "sensor_mV"] == -1
    assert data.metadata.loc["b", "Sulfanilamide"] == 0


@pytest.mark.parametrize("old,new", [
    (b"NaN,", b"100,"),       # Unexpected corner
    (b"255", b"250"),         # Duplicate excitation
    (b"340.4", b"325"),       # Descending emission
    (b"330.5", b"NaN"),       # Missing wavelength
    (b"250", b"-1"),          # Nonphysical wavelength
    (b"4,5,6", b"4,5"),       # Ragged row
    (b"4,5,6", b"4,?,6"),     # Unknown text
    (b"4,5,6", b"4,5,6#?"),   # An unexpected qualifier must not be ignored
    (b"4,5,6", b"4,inf,6"),   # Nonfinite measurement
])
def test_invalid_csv(old, new):
    with pytest.raises(ValueError):
        read_eem(BytesIO(CSV.replace(old, new)), "A.csv")


def test_invalid_matrix_and_units():
    eem = read_eem(BytesIO(CSV), "A.csv")
    with pytest.raises(ValueError, match="shape"):
        validate_eem(replace(eem, intensity=eem.intensity.T))
    with pytest.raises(ValueError, match="missing"):
        validate_eem(replace(eem, intensity=np.full((2, 3), np.nan)))
    with pytest.raises(ValueError, match="nm"):
        validate_eem(replace(eem, wavelength_unit="µm"))


@pytest.mark.parametrize("column,values", [
    ("Sample name", ["A", "A"]),
    ("Sample name", [None, "A"]),
    ("Sample name", [" A", "b"]),
    ("Sulfanilamide (µg/L)", ["<0.5", 2]),
    ("Sensor reading (Millivolt)", [1, "N/A"]),
])
def test_invalid_ods_values(tmp_path, table, column, values):
    path = tmp_path / "test.ods"
    table[column] = values
    table.to_excel(path, engine="odf", index=False)
    with pytest.raises(ValueError, match="IDs|sample ID|qualified"):
        read_metadata(path)


@pytest.mark.parametrize("header", ["Sulfanilamide (mg/L)", "Sulfaguanidine (µg/L)"])
def test_incorrect_units_or_duplicate_ods_header(tmp_path, table, header):
    path = tmp_path / "test.ods"
    table.rename(columns={"Sulfanilamide (µg/L)": header}).to_excel(path, engine="odf", index=False)
    with pytest.raises(ValueError, match="columns or units"):
        read_metadata(path)


@pytest.mark.parametrize("change,reason", [
    ({"sample_id": "A"}, "duplicate"),
    ({"sample_id": "B"}, "Missing metadata"),  # Case-sensitive, no fuzzy joins
    ({"intensity_unit": "counts"}, "unit"),
    ({"excitation_nm": np.array([250, 255, 261])}, "grid"),
    ({"emission_nm": np.array([330.5, 340.5])}, "grid"),
])
def test_incompatible_eems(change, reason):
    first = read_eem(BytesIO(CSV), "A.csv")
    second = replace(read_eem(BytesIO(CSV), "b.csv"), **change)
    metadata = pd.DataFrame({"compound": [0, 1]}, index=["A", "b"])
    with pytest.raises(ValueError, match=reason):
        align([first, second], metadata, ("compound",), "µg/L")


@pytest.mark.parametrize("value", [-1, np.inf])
def test_invalid_concentration(value):
    metadata = pd.DataFrame({"compound": [value]}, index=["A"])
    with pytest.raises(ValueError, match="concentration"):
        align([read_eem(BytesIO(CSV), "A.csv")], metadata, ("compound",), "µg/L")


def test_download_verification_and_no_overwrite(monkeypatch, tmp_path):
    """No network access. A bad response must never become a source file."""
    path = tmp_path / "test.csv"
    monkeypatch.setattr(acquisition, "FILES", {path.name: (1, sha256(CSV).hexdigest())})
    responses = iter([b"error page", CSV])
    monkeypatch.setattr(acquisition, "urlopen", lambda *a, **kw: BytesIO(next(responses)))
    with pytest.raises(FileNotFoundError):
        acquisition.prepare_files(tmp_path)
    with pytest.raises(ValueError, match="SHA-256"):
        acquisition.prepare_files(tmp_path, download=True)
    assert not list(tmp_path.iterdir())
    acquisition.prepare_files(tmp_path, download=True)
    assert path.read_bytes() == CSV
    acquisition.prepare_files(tmp_path, download=True)  # Cache hit, no third request
    path.write_bytes(b"local edits")
    with pytest.raises(ValueError, match="SHA-256"):
        acquisition.prepare_files(tmp_path, download=True)
    assert path.read_bytes() == b"local edits"
