# How the Stage 1 run works

The unit of observation is a released sample ID. Each has one two-dimensional excitation–emission matrix (EEM) and one row of metadata. We keep the source authors’ data scale, missingness and sample names. For laboratory procedures and literature references see [the study notes](scientific_background.md).

## 1. Establish provenance before reading measurements

[acquisition.py](../src/aerochemical/acquisition.py) pins three files in [DTU v1](https://doi.org/10.11583/dtu.28106633.v1). It verifies SHA-256 for every run, including the readme. Only the explicit download option fetches absent inputs. It validates a temporary file before creating a final name and refuses to replace existing files. The [source register](../data/DATA_SOURCES.md) lists original names, Figshare IDs, published MD5 checksums and recovery instructions.

The raw directory contains the **release as supplied**. The data producers already corrected the EEMs. Their original detector counts, blank scans, masks with reason codes and optical calibration curves are unavailable here. We do not repeat their corrections or the sensor baseline subtraction.

## 2. Parse the grid, then join

[ingestion.py](../src/aerochemical/ingestion.py) reads the original ZIP in sorted member-name order without extracting files. The corner is a NaN placeholder. Following the [depositor readme](https://ndownloader.figshare.com/files/51518186), the first row after that corner gives excitation in nm and the first column gives emission in nm. The numeric interior becomes a 64-bit floating-point matrix.

[validation.py](../src/aerochemical/validation.py) requires finite, positive, strictly increasing axes, a matching matrix shape, and exact agreement of axes and intensity units across samples. It rejects infinite and wholly missing matrices. Finite negative values can occur in corrected signals and are preserved. Numeric zeros are observations in the release, even in regions where the same coordinate is zero for every sample. Their physical meaning needs clarification.

The ODS reader checks the exact `Sheet1` column names and units before renaming. Blank cells become missing. Unexpected text qualifiers stop this adapter for review. Negative chemical values and infinities fail validation. The field sensor can have negative readings. Its millivolts remain separate from laboratory Raman units (R.U.) and chemical concentrations (µg/L).

For example, `processed/DP10d112s02.csv` matches only the literal `Sample name` value `DP10d112s02`. Both sides must contain unique, nonempty IDs and identical ID sets. Any discrepancy stops the run. The validator reorders metadata by the matrix IDs. It never joins on row position or inferred location. A SHA-256 digest of each matrix flags byte-identical arrays under different IDs for review. This check cannot identify near duplicates, physical replicates or mislabeled containers.

## 3. Export without spectral transformation

[preprocessing.py](../src/aerochemical/preprocessing.py) adds counts and a single inspection coordinate. It does no interpolation, smoothing, clipping, imputation, baseline correction, sample scaling or normalization. CSV fields with no reported value are empty. The following outputs are under [data/processed/dtu-28106633-v1](../data/processed/dtu-28106633-v1/).

| File | Structure and meaning |
|---|---|
| `eems.npz` | `intensity[i, j, k]` belongs to `sample_id[i]`, `emission_nm[j]`, `excitation_nm[k]`. Also includes `dimensions`, `intensity_unit` and `source_doi`. NaNs remain NaNs. Load with `allow_pickle=False`. |
| `samples.csv` | One row per matrix in the same order as the NPZ, including the ZIP member, `sensor_mV`, a possible group, three cell counts, count of numeric analytes, the inspection intensity and the three-compound sum. |
| `concentrations.csv` | One row for every sample and analyte combination, including blanks. Keys are `sample_id` and `analyte`. Fields are `value`, `unit` and `status` (`numeric` or `blank`). A numeric entry does not certify that a laboratory quantification limit was met. |
| `missing_counts.csv` | Rows give emission in nm, other column headers give excitation in nm. Each cell counts EEMs with a NaN there, out of 140. |

The leading `DP` followed by digits is copied to `dp_prefix`. The suffix is never converted into a depth, time or replicate code. There are 46 prefixes and 43 occur multiple times. Treat this grouping as a clue to dependence pending a verified sampling map.

### Example lookup

From the repository root after installation, run the following to inspect one value without estimating a missing wavelength.

```bash
python scripts/inspect_sample.py DP10d112s02 --excitation 255 --emission 340.4
```

The expected result is about 90.951361 R.U. and a table with four numeric chemical values. The following Python reads the same coordinate directly.

```python
import numpy as np

with np.load("data/processed/dtu-28106633-v1/eems.npz", allow_pickle=False) as d:
    i, = np.flatnonzero(d["sample_id"] == "DP10d112s02")
    j, = np.flatnonzero(d["emission_nm"] == 340.4)
    k, = np.flatnonzero(d["excitation_nm"] == 255)
    print(d["intensity"][i, j, k], d["intensity_unit"].item())
```

## 4. Define the descriptive comparisons

[Vinther et al. (2025), §§3.1–3.3, Fig. 3](https://doi.org/10.1016/j.chemosphere.2024.144009) motivated the nominal 255/340 nm comparison and the choice of compounds. We use **255/340.4 nm**, the closest available measured pair. The field sensor’s nominal 255/350 nm setting is different. No channel search was conducted.

- `ex255_em340p4_RU` stores one observed EEM cell for each of the 140 samples. It is not a band-integrated response.
- `complete_trio_sum_ug_L` adds the reported µg/L values of `SulfanilicAcid`, `Sulfanilamide` and `Sulfaguanidine` only when all three are numeric. A missing component makes the sum missing. Individual zeros remain zero. This explicit rule is our inspection choice and does not reproduce every analysis decision in the paper.
- Figure 6 pairs the same cell separately with reported sulfanilic acid and with the complete sum. We display all finite pairs without fitting or filtering outliers.
- Figure 7 partitions all samples by the presence of those three numeric concentrations. It reports the median and cumulative distribution of the same EEM cell within each group. This comparison checks for selection effects. The groups are defined by data availability and have no assigned pollution category.

## 5. Read the displays and audit

[visualization.py](../src/aerochemical/visualization.py) uses the first two sorted IDs, without selecting them for chemistry, in Figures 1–2. The heatmaps place tiles at the original wavelength centers, including unequal emission spacing. A common symmetric log color scale separates large and small values while showing zero and negatives. The linear region is ±0.01 R.U. The emission traces use the 255 and 345 nm columns to illustrate two parts of the grid. Adjacent dots are joined only for display.

Figure 3 counts finite cells and per-matrix medians separately. Cumulative percentages count values at or below each x coordinate divided by the corresponding finite count. Figure 4 divides the number missing at each wavelength pair by the number of EEMs. Chemical and sensor blanks have the same denominator. Figure 5 takes the minimum, 25th percentile, median, 75th percentile and maximum of each analyte’s numeric values using NumPy's default linear sample quantiles. The x axis is linear up to 0.1 µg/L to retain zeros. Figure 7 uses a log axis because this particular EEM cell was strictly positive in all 140 samples. All display scale choices leave the stored values unchanged.

[quality.py](../src/aerochemical/quality.py) writes [Markdown](../results/quality.md) and [strict JSON](../results/quality.json). Null summary values mean unavailable. Reported chemistry below 0.2 µg/L is counted as a review prompt across columns, using the low end of the paper’s sulfonamide method range. This is not a universal censoring rule. Detailed sensor flags and exact input hashes are in the JSON.

## 6. Extend the workflow

Give each new release its own source register entry, hashes and parser. Return one `EEM` per acquisition, validate a shared grid within each collection and keep source units explicit. Use a distinct measurement ID and sample crosswalk if repeat scans exist. Preserve assay qualifiers, uncertainty and reporting limits as separate fields where supplied. Avoid concatenating datasets with unlike measurement scales. The DTU feature, study-specific diagnostics and plot choices belong to this release. Add separate ones for a new study, along with independent file and pairing tests.
