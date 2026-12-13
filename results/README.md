# Inspecting the Grindsted samples

[Quality report](quality.md) · [Machine-readable audit](quality.json) · [Exported measurements](../data/processed/dtu-28106633-v1/) · [Methods](../docs/methodology.md)

All seven figures use experimental data from [Vinther et al., DTU v1](https://doi.org/10.11583/dtu.28106633.v1). The original authors applied the fluorescence corrections. AeroChemical aligned the measurements and produced these summaries. See [attribution and CC BY 4.0 terms](../data/DATA_SOURCES.md).

## Which records would a complete-case analysis leave out?

The study discusses the sum of three compounds. Only 78 of 140 samples have numeric values for all three. At the observed 255/340.4 nm wavelength pair, those samples have a median of 36.46 Raman units (R.U.). The other 62 have a median of 0.20 R.U. The curves overlap. Filtering on chemistry availability could leave low signals poorly represented. We cannot determine why the values are missing.

![Distributions of a laboratory EEM coordinate grouped by availability of three concentrations](figures/07_coverage.png)

## How to read a matrix

Choose an excitation wavelength along the bottom and follow the column upward to see the response at each emission wavelength. The same colors represent the same intensities across these samples. The shared DP10 prefix is a reason to check sample dependence.

![Two laboratory EEMs with missing regions shown in gray](figures/01_eems.png)

At excitation 255 nm, the exported intensity for DP10d112s02 at emission 340.4 nm is about 90.95 R.U. For DP10d80s02 it is 193.49 R.U. This is a measured difference. Several substances can contribute to each response.

![Emission traces for the two samples at 255 and 345 nm](figures/02_emission.png)

## How intensity and missingness vary

The cell-level curve gives more weight to samples with more finite cells. The second curve reduces each matrix to one median for this display only. The jump near zero includes structured zeros.

![Cumulative fluorescence distribution for cells and sample medians](figures/03_intensity.png)

The diagonal bands show that missing EEM values are structured by wavelength. Do not fill them with zeros. Three analytes have no numeric entries in the entire release.

![Wavelength-specific missing fractions and blank field counts](figures/04_missingness.png)

## How much reference chemistry is available?

Each row includes only numeric entries for that compound. Compare the sample counts as well as the range. The distributions can be sensitive to laboratory reporting thresholds.

![Chemical concentration ranges and quartiles in micrograms per liter](figures/05_concentrations.png)

## How do two reference quantities relate to the same cell?

The left panel uses the 105 reported sulfanilic acid values. The right requires all three components of the study sum. Both panels contain observations from the same campaign, and the sum itself includes sulfanilic acid. These panels cannot establish specificity or out-of-sample performance.

![Unfitted exploratory scatterplots against individual and summed chemical concentrations](figures/06_exploratory_pairs.png)
