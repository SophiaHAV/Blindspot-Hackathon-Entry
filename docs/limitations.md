# What these measurements can support

**The present result is a checked collection of laboratory measurements with paired metadata.** It can support inspection of spectral patterns, data coverage and candidate associations within one groundwater study.

| Constraint | Consequence for the next experiment |
|---|---|
| One pharmaceutical plume in Denmark, sampled in 2021 | No evidence of geographic transfer to Ukraine, Sudan, other sites or surface waters. Acquire a separate campaign with natural background samples and independent assays. |
| Repeated DP prefixes, no verified well, depth or batch crosswalk | File count is not the number of independent sites. Confirm grouping before any train/test split. Keep related measurements together. |
| Six discordant cases discussed in the paper | The authors suspected sample mislabeling. Do not guess the IDs, remove observations based on a model or relabel them without a verified correction. |
| 1,271 blank chemistry cells and 32 reported values below 0.2 µg/L | Blank does not establish absence. Ask for the codebook, analyte-specific detection and quantification limits, precision and uncertainty. Report coverage and sensitivity to any future censoring rules. |
| Only 78 complete three-compound sums | A model evaluated on that subset could underrepresent weak fluorescence. Compare the signal distributions before choosing a target population. |
| Shared spectral bands, co-occurring substances and dissolved organic matter | Correlation with chemistry can reflect an indirect proxy. It cannot establish molecular identification, causality, water safety or toxicity. |
| Variable integration times, relative units, scatter removal, repeated zeros and negative corrected cells | Neither an absolute photon budget nor a new detection limit can be recovered here. Recover masks and instrument calibration before physical modeling. |
| Filtered groundwater measured in a cuvette | Airborne and orbital sensing introduce surface, depth, water-column and atmospheric effects absent from these measurements. Cost, range and geographic performance remain open. |

The optional USGS sources remain catalog-level investigations. Produced water differs chemically from freshwater affected by a petroleum spill. Mercury associations would be indirect. See [the dataset register](../data/DATA_SOURCES.md) and [the original paper](https://doi.org/10.1016/j.chemosphere.2024.144009).
