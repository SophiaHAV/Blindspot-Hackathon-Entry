# DTU groundwater · quality report

Data from [Vinther et al., DTU v1](https://doi.org/10.11583/dtu.28106633.v1) · [attribution and source files](../data/DATA_SOURCES.md) · [full audit](quality.json)

**140 exact ID matches** passed the one-to-one join. 121 have at least one reported concentration. 19 have no numeric chemistry.

## Identity and dependence

- No duplicate or unmatched IDs passed validation. 0 groups of byte-identical matrices.
- 46 distinct DP prefixes, 43 repeated. Shared prefixes suggest dependence within one plume. Their physical meaning needs verification.
- The paper discusses six discordant observations and possible mislabeling. All IDs and observations are retained. No corrected crosswalk was available.

## Laboratory EEMs

- 82 emission rows (330.7–598.7 nm) × 71 excitation columns (240–450 nm). Grids are identical across files.
- 140,939 / 815,080 cells missing (17.29%). 940 wavelength pairs are missing throughout.
- 674,141 finite cells. Range -1.99994 to 369.64 R.U. Includes 3,155 negatives and 82,464 zeros. 589 wavelength pairs are always zero.
- The source authors removed scatter. Individual reasons for missing cells and structured zeros are unknown. No replacement, clipping or rescaling was applied.

## Field sensor and laboratory chemistry

Sensor readings span -8 to 2919 mV (80 numeric, 60 blank). 1 negative and 23 above 2,000 mV. Check baseline and sensor linearity before quantitative use.

Of 1,820 concentration cells, 549 are numeric, including 3 zeros. 1,271 are blank. 32 entries across analytes fall below 0.2 µg/L. The paper gives a sulfonamide method range of 0.2–0.5 µg/L. No per-analyte threshold, uncertainty or censoring rule was inferred.

| Analyte as supplied | Numeric | Blank | Zero | Min (µg/L) | Median (µg/L) | Max (µg/L) |
|:---|---:|---:|---:|---:|---:|---:|
| Sulfaguanidine | 88 | 52 | 0 | 0.1 | 11 | 242.6 |
| Sulfanilamide | 98 | 42 | 0 | 0.1 | 10.6 | 494 |
| Sulfacarbamide | 64 | 76 | 0 | 0.1 | 2.7 | 41.4 |
| Sulfacetamide | 0 | 140 | 0 | — | — | — |
| Sulfadiazine | 25 | 115 | 0 | 0.1 | 0.5 | 2.4 |
| Nikethamide | 50 | 90 | 2 | 0 | 1.2 | 47.1 |
| Sulfapyridine | 0 | 140 | 0 | — | — | — |
| Sulfathiazole | 28 | 112 | 0 | 0.1 | 0.6 | 17.5 |
| Sulfamerazine | 24 | 116 | 0 | 0.1 | 1.05 | 11 |
| Sulfamethazine | 38 | 102 | 0 | 0.1 | 6.2 | 590 |
| Sulfamethizole | 29 | 111 | 0 | 0.1 | 1.2 | 295.5 |
| Sulfamethoxazole | 0 | 140 | 0 | — | — | — |
| SulfanilicAcid | 105 | 35 | 1 | 0 | 1783.9 | 12907.1 |

Medians use reported values only. A dash means there were none.

## Exploratory comparison

78 observations have numeric sulfanilic acid, sulfanilamide and sulfaguanidine values and a finite measurement at excitation 255 nm and emission 340.4 nm. The sum is defined only for those complete rows.

Median fluorescence here is **36.46 R.U.** for the 78 rows with all three values and **0.20 R.U.** for the 62 others. See the [coverage comparison](figures/07_coverage.png). Selecting complete rows changes the observed signal distribution. The source does not establish the reason for missing chemistry. No independent validation, detection threshold or causal interpretation follows.

See [methods](../docs/methodology.md) and [limitations](../docs/limitations.md).
