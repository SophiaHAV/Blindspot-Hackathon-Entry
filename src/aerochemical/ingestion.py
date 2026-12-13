"""Adapter for Vinther et al., DTU 28106633 v1. The release is already processed."""

from pathlib import Path, PurePosixPath
from typing import BinaryIO
from zipfile import ZipFile

import numpy as np
import pandas as pd

from .acquisition import prepare_files
from .validation import Dataset, EEM, align, check_ids, validate_eem

# Exact spelling and case in the ODS. Check the full header before renaming.
ANALYTES = (
    "Sulfaguanidine", "Sulfanilamide", "Sulfacarbamide", "Sulfacetamide",
    "Sulfadiazine", "Nikethamide", "Sulfapyridine", "Sulfathiazole",
    "Sulfamerazine", "Sulfamethazine", "Sulfamethizole", "Sulfamethoxazole",
    "SulfanilicAcid",
)
CONCENTRATION_UNIT = "µg/L"
SENSOR = "Sensor reading (Millivolt)"
ID = "Sample name"


def read_eem(stream: BinaryIO, member: str) -> EEM:
    """Parse a single CSV. A NaN corner separates two numerical wavelength axes."""
    try:
        grid = np.loadtxt(stream, delimiter=",", ndmin=2, comments=None)
    except ValueError as exc:
        raise ValueError(f"{member}: invalid numerical CSV or ragged rows") from exc
    if grid.size == 0 or not np.isnan(grid[0, 0]):
        raise ValueError(f"{member}: expected a NaN corner")
    result = EEM(
        sample_id=PurePosixPath(member).stem,
        excitation_nm=grid[0, 1:],
        emission_nm=grid[1:, 0],
        intensity=grid[1:, 1:],
        intensity_unit="R.U.",
        source_member=member,
    )
    validate_eem(result)
    return result


def read_archive(path: Path) -> list[EEM]:
    # Read ZipInfo objects (also catches repeated paths during subsequent ID checks).
    with ZipFile(path) as archive:
        matrices = []
        for item in sorted(archive.infolist(), key=lambda info: info.filename):
            if item.is_dir():
                continue
            if not item.filename.endswith(".csv"):
                raise ValueError(f"Unexpected archive member {item.filename}")
            with archive.open(item) as stream:
                matrices.append(read_eem(stream, item.filename))
    return matrices


def read_metadata(path: Path) -> pd.DataFrame:
    """Keep blanks as missing, reject unexpected headers, units and qualifiers."""
    # header=None avoids pandas silently renaming duplicated column headings.
    raw = pd.read_excel(path, sheet_name="Sheet1", engine="odf", header=None,
                        dtype=object, keep_default_na=False)
    names = {ID: "sample_id", SENSOR: "sensor_mV"}
    names.update({f"{a} ({CONCENTRATION_UNIT})": a for a in ANALYTES})
    headers = raw.iloc[0].tolist()
    if len(headers) != len(names) or set(headers) != set(names):
        raise ValueError(f"Unexpected metadata columns or units. Expected {list(names)}, got {headers}")
    frame = raw.iloc[1:].copy()
    frame.columns = [names[key] for key in headers]
    frame = frame.set_index("sample_id")
    check_ids(frame.index, "metadata")
    for column in frame:
        values = frame[column]
        numeric = pd.to_numeric(values.mask(values.eq("")), errors="coerce").astype(float)
        bad = values.ne("") & ~np.isfinite(numeric)
        if bad.any():
            raise ValueError(f"Invalid or qualified {column} for {frame.index[bad].tolist()}")
        frame[column] = numeric
    return frame


def load_dtu(directory: Path, *, download: bool = False) -> Dataset:
    prepare_files(directory, download=download)
    eems = read_archive(directory / "a_eems.zip")
    metadata = read_metadata(directory / "b_metadata.ods")
    return align(eems, metadata, ANALYTES, CONCENTRATION_UNIT)
