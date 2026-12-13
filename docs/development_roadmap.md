# Development roadmap

Stage 1 ends at source verification, standardized export, descriptive inspection and reproducibility tests. The following are future research decisions.

## Stage 2 · Define a validation set before fitting anything

1. Confirm the meaning of blank chemistry cells, zeros and values near method limits with the depositors. Ask for the sampling map, repeat structure, flags and any corrections to suspect IDs. Retain the versioned originals.
2. Obtain a second independently assayed site or campaign. Reserve a full campaign for a transfer test if possible. With only one plume, any grouped study remains internal validation.
3. Predeclare an analyte or mixture target, eligible rows, censoring rule and error measures. Show who is excluded. Use a training-set median predictor as a reference, then test an interpretable regression. Keep preprocessing, tuning and feature selection inside grouped training folds. Never treat the sensor or a co-measured concentration as available to a spectra-only instrument.
4. Report errors by signal range and group, uncertainty and outliers. Establish what the model estimates before making any chemical-specific claim.

## Stage 3 · Evaluate spectral channels

Compare complete EEMs, fixed literature channels, channels selected on clean training data and channels selected with physically justified measurement degradation. Evaluate each using the same independent groups. Count channels separately from hardware cost. Do not infer actual filter behavior from a single EEM coordinate.

## Stage 4 · Build and validate a forward model

Require calibrated radiometry and instrument measurements before estimating absolute limits. Separate excitation and emission paths through water and air. Account for absorption, scattering, depth, surface effects, clouds, altitude, aperture, excitation energy, filter bandwidth, detector response, background, photon statistics and electronic noise. Validate each contribution against measurements with documented uncertainty.

### Prior work for Stage 4

The [Italian Space Agency’s CALIGOLA overview](https://www.asi.it/en/earth-science/caligola-mission/) describes a planned three-wavelength lidar with elastic, Raman and fluorescence measurements. [Dionisi et al. (2026), *EPJ Web of Conferences* 362, 05007](https://doi.org/10.1051/epjconf/202636205007) describe PROTEO, a proposed ocean-colour performance simulator. The [university copy](https://iris.unibas.it/bitstream/11563/215296/1/epjconf_clrc-ilrc2026_05007.pdf) provided the full text when the publisher link returned HTTP 403.

Sections 2–4 separate forward simulation from retrieval. Model the air–water interface, water column, bottom and background light separately, then test retrieval against independent reference measurements. The paper associates 450 nm fluorescence with coloured dissolved organic matter and an optional 685 nm channel with chlorophyll *a*. The DTU emission grid ends at 598.7 nm, so it cannot evaluate that second channel. Even within the grid, a laboratory Raman-normalized intensity cannot specify an orbital photon return. These sources offer a design precedent without establishing pharmaceutical sensitivity or detection limits.

## Stage 5 · Compare robust instrument configurations

Only after validating the forward model, compare sensitivity and retrieval error across sites and conditions alongside power, mass, coverage, complexity and cost. A Pareto frontier would require defensible engineering constraints and costs for each design.

## Stage 6 · Extend the measurement domain

Introduce atmospheric studies as separate collections with their own calibration, units, observational geometry and references. Evaluate additional techniques, including Raman, backscatter and polarization, against explicit scientific objectives.
