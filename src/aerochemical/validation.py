"""Checks for shared-grid EEMs and sample-keyed tables. No repairs or fuzzy joins."""

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class EEM:
    sample_id: str
    excitation_nm: np.ndarray
    emission_nm: np.ndarray
    intensity: np.ndarray  # [emission, excitation]
    intensity_unit: str
    source_member: str
    wavelength_unit: str = "nm"


@dataclass(frozen=True)
class Dataset:
    """The index of metadata gives the order of the first axis of intensity."""

    excitation_nm: np.ndarray
    emission_nm: np.ndarray
    intensity: np.ndarray
    intensity_unit: str
    metadata: pd.DataFrame
    members: list[str]
    analytes: tuple[str, ...]
    concentration_unit: str


def check_ids(ids: pd.Index, source: str) -> None:
    if any(not isinstance(k, str) or not k.strip() or k != k.strip() for k in ids):
        raise ValueError(f"{source}: blank, non-text or whitespace-padded sample ID")
    if ids.has_duplicates:
        raise ValueError(f"{source}: duplicate IDs {ids[ids.duplicated()].tolist()}")


def validate_eem(eem: EEM) -> None:
    if eem.wavelength_unit != "nm" or not eem.intensity_unit.strip():
        raise ValueError(f"{eem.sample_id}: expected nm and an explicit intensity unit")
    for label, axis in [("excitation", eem.excitation_nm), ("emission", eem.emission_nm)]:
        if (axis.ndim != 1 or axis.size < 2 or not np.isfinite(axis).all()
                or (axis <= 0).any() or (np.diff(axis) <= 0).any()):
            raise ValueError(f"{eem.sample_id}: invalid {label} axis, expected increasing positive nm")
    if eem.intensity.shape != (eem.emission_nm.size, eem.excitation_nm.size):
        raise ValueError(f"{eem.sample_id}: shape must equal (emission, excitation)")
    if np.isinf(eem.intensity).any() or np.isnan(eem.intensity).all():
        raise ValueError(f"{eem.sample_id}: infinite or wholly missing EEM")


def align(eems: list[EEM], metadata: pd.DataFrame, analytes: tuple[str, ...],
          concentration_unit: str) -> Dataset:
    """Require exact, unique IDs on both sides and a common, unaltered grid."""
    if not eems:
        raise ValueError("No EEM files found")
    ids = pd.Index([eem.sample_id for eem in eems], name="sample_id")
    check_ids(ids, "EEM")
    check_ids(metadata.index, "metadata")
    if not metadata.columns.is_unique or len(analytes) != len(set(analytes)):
        raise ValueError("Duplicate metadata fields or analytes")
    if not concentration_unit.strip() or set(analytes) - set(metadata.columns):
        raise ValueError("Missing concentration unit or analyte columns")

    eem_ids = set(ids)
    metadata_ids = set(metadata.index)
    if eem_ids != metadata_ids:
        raise ValueError(f"Missing metadata {sorted(eem_ids - metadata_ids)}, "
                         f"missing EEMs {sorted(metadata_ids - eem_ids)}")

    first = eems[0]
    for eem in eems:
        validate_eem(eem)
        if first.intensity_unit != eem.intensity_unit:
            raise ValueError(f"{eem.sample_id}: incompatible intensity unit")
        if not (np.array_equal(first.excitation_nm, eem.excitation_nm)
                and np.array_equal(first.emission_nm, eem.emission_nm)):
            raise ValueError(f"{eem.sample_id}: wavelength grid differs from {first.sample_id}")

    data = metadata.reindex(ids)
    values = data[list(analytes)].to_numpy(dtype=float)
    if np.isinf(values).any() or (values < 0).any():
        raise ValueError("Infinite or negative chemical concentration")

    return Dataset(
        excitation_nm=first.excitation_nm,
        emission_nm=first.emission_nm,
        intensity=np.stack([eem.intensity for eem in eems]),
        intensity_unit=first.intensity_unit,
        metadata=data,
        members=[eem.source_member for eem in eems],
        analytes=analytes,
        concentration_unit=concentration_unit,
    )
