# Stage 1 report · 13 December 2026

**AeroChemical now ingests experimental fluorescence matrices and aligns them with independent chemical measurements.** The output is a reproducible data inspection workflow. Retrieval and hardware performance remain open research questions.

## What was acquired

| Candidate | Access and decision |
|---|---|
| [Grindsted pharmaceutical groundwater](https://doi.org/10.11583/dtu.28106633.v1) | Acquired the complete v1 release and read the associated paper. All three files matched the publisher's MD5 checksums. The exact sample keys and independent chemical measurements make this the first experiment. |
| [USGS produced waters](https://doi.org/10.5066/P9YYDQ2O) | Catalogs and a related conference abstract describe 18 produced waters from six plays. Experimental files returned HTTP 403. No individual petroleum-contaminant labels were verified. |
| [USGS Delta mercury](https://doi.org/10.5066/P9O85MN7) | Catalogs describe spectral and chemistry files and 33 repeatedly sampled sites. This is a site count. Experimental files returned HTTP 403. No sample-level crosswalk was verified. Any mercury relationship would be indirect. |

The [source register](../data/DATA_SOURCES.md) includes attribution, verification status, filenames and download endpoints. None of the USGS data or test fixtures entered the analysis. The journal's separate supplementary files were unavailable. The DTU release and full paper were sufficient for this stage.

## Observations

- The 140 EEMs all share an 82 × 71 grid with 330.7–598.7 nm emission and 240–450 nm excitation. There are 674,141 finite intensities and 140,939 missing cells. Negative corrected intensities and zeros were preserved. None of the matrices were byte-identical.
- The ODS contains sample name, field fluorescence sensor reading in mV and 13 chemical columns in µg/L. The [analyte table](../results/quality.md) gives all names, counts and ranges. Eighty samples have field readings. Of the 1,820 chemical cells, 549 are numeric, with at least one value in 121 samples. Three analyte columns are entirely blank.
- At the measured 255/340.4 nm coordinate, the 78 rows with all three study compounds reported have median 36.46 R.U. The other 62 have median 0.20 R.U. [The group distributions](../results/figures/07_coverage.png) show why a complete-case study may disproportionately exclude weak signals. No cause is assigned to the missingness.
- The [source paper](https://doi.org/10.1016/j.chemosphere.2024.144009) describes one groundwater plume, possible sample mislabeling and overlapping fluorescence. The IDs have 46 distinct DP prefixes, 43 repeated. The source provides neither a verified grouping map nor analyte-specific reporting flags. Exact file correspondence cannot establish independence, physical identity or specificity.

## Delivered and verified

The [Python package](../src/aerochemical/), [notebook](../notebooks/01_dataset_exploration.ipynb) and [sample lookup](../scripts/inspect_sample.py) use CPU-only tools. The [processed data](../data/processed/dtu-28106633-v1/) include an NPZ cube, a sample table, a long chemistry table and counts of missing measurements by wavelength. The [figure gallery](../results/README.md) contains seven PNGs. Both [Markdown](../results/quality.md) and [JSON](../results/quality.json) audits were generated.

**32 tests passed** on CPython 3.12.14 in two environments. The clean environment used NumPy 2.5.5, pandas 3.0.6 and Matplotlib 3.11.2. The other used NumPy 2.3.5, pandas 2.2.3 and Matplotlib 3.10.8. The 26 offline fixture cases cover parsing, failures, units, matching and safe downloads. Six release tests include independent comparison of every exported intensity and metadata value to the source, unchanged original hashes, and repeatable exports. The notebook ran in Jupyter locally. Hosted Colab execution remains unverified.

The project uses real incremental Git commits on top of the original repository. See [AI assistance](ai_assistance.md) and [reproduction instructions](../README.md).

## What needs human input next

No manual acquisition is required for the DTU workflow. For the optional USGS studies, the linked instructions specify local archive names and known metadata filenames. Original attachment names behind the access errors could not be verified.

Before proposing a Stage 2 validation split, request sampling locations and group mappings, corrections to any mislabeled samples, and clarification of blank, zero and sub-limit chemistry from the depositors. Seek an independent campaign with strong and weak signals. Then compare a simple group-held-out baseline to an interpretable regression, with any feature selection confined to training groups. See [the roadmap](development_roadmap.md) and [limitations](limitations.md).
