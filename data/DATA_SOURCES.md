# Dataset register · 13 December 2026

## Selected release · DTU groundwater campaign

**Attribution.** Laila Vinther, Mette Martina Broholm, Anna-Ricarda Schittich, Ursula McKnight, Therese Haugsted, Helene Draborg, Poul Løgstrup Bjerg and Urban Wünsch (2025). [Data for “Fluorescence spectroscopy as an indicator tool for pharmaceutical contamination in groundwater and surface water”](https://doi.org/10.11583/dtu.28106633.v1), DTU Data, version 1, 7 January 2025. Licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The three files below are redistributed unchanged. Reorganization, validation, tables, displays and descriptive summaries are by AeroChemical. These changes imply no endorsement. The code has no software license yet.

**Why first.** This was the only candidate with downloadable two-dimensional fluorescence measurements and independent chromatography-based chemistry that we could match by sample ID. [Vinther et al. (2025)](https://doi.org/10.1016/j.chemosphere.2024.144009) describe the single Grindsted groundwater plume. See the [study notes](../docs/scientific_background.md) for analytical methods and the authors’ warning about possible mislabeling.

**What was checked.** The DOI landing page returned HTTP 403 here. The [versioned Figshare API](https://api.figshare.com/v2/articles/28106633/versions/1) and all three attachment endpoints worked. We compared each file with the published MD5, then pinned SHA-256 in [acquisition.py](../src/aerochemical/acquisition.py). A repeat download reproduced the bytes. The repository includes the inputs so a normal run needs no data connection.

| File and direct download | Bytes | Published MD5 |
|---|---:|---|
| [a_eems.zip](https://ndownloader.figshare.com/files/51518081) | 5,216,736 | `c9e14f0f59bbb0584e1309ee5c7ede13` |
| [b_metadata.ods](https://ndownloader.figshare.com/files/51518084) | 10,678 | `feca560b697947679c9eea8ed0f068b0` |
| [readme.txt](https://ndownloader.figshare.com/files/51518186) | 1,425 | `c3809c6e53d4d25ca95a27668bb6223d` |

For manual recovery, download all three with the original names into `data/raw/dtu-28106633-v1/`. Keep the ZIP intact and the readme byte-for-byte, including its line endings. If the browser displays the readme, save the linked file directly. Run `python -m aerochemical` from the project root to verify and process. If a file fails verification, move the suspect copy to a separate folder for inspection and use `python -m aerochemical --download` to restore missing files. Never replace a hash just to pass verification.

Each of the 140 CSV files inside `processed/` matches a distinct entry in the ODS sheet `Sheet1`. Each has 82 emission rows (330.7–598.7 nm) and 71 excitation columns (240–450 nm) of processed fluorescence in Raman units. The ODS contains sample IDs, one sensor reading column in mV and 13 concentration columns in µg/L. Only 10 analytes have any numeric values. See [quality report](../results/quality.md) for all counts and ranges. Individual coordinates, depths, timestamps, batch IDs, per-sample uncertainty and censoring flags are unavailable here.

## Alternative releases

Neither USGS dataset contributes to the figures, quality counts or exported tables. The records below distinguish catalog descriptions from observations verified in actual files. Their acquisition is optional.

## USGS produced waters · optional comparison dataset

Matthew S. Varonka, Bonnie McDevitt, Aaron M. Jubb, Madalyn S. Blondes, Mark A. Engle, Tanya J. Gallegos and Jenna L. Shelton (2022). [*Absorbance and Fluorescence Excitation-Emission Matrix Data for Produced Waters from Oil and Gas Producing Basins in the United States*](https://doi.org/10.5066/P9YYDQ2O), USGS. The [DataCite record](https://api.datacite.org/dois/10.5066/P9YYDQ2O) has an empty rights list. [Data.gov](https://catalog.data.gov/dataset/absorbance-and-fluorescence-excitation-emission-matrix-data-for-produced-waters-from-oil-a) marks access as public but lists no license. Check use constraints and any third-party rights before redistribution.

- The two catalog records describe **18 samples from six U.S. unconventional petroleum plays**, with EEMs of fluorescent dissolved organic matter, absorption spectroscopy and non-purgeable dissolved organic carbon analysis. This is a source-reported count. No measurement files from this release entered the pipeline.
- A [related Goldschmidt abstract by McDevitt et al. (2022)](https://doi.org/10.46427/gold2022.9368) ([PDF](https://goldschmidtabstracts.info/2022/9368.pdf)) describes the same sample count across Eagle Ford, Wolfcamp/Cline, Marcellus, Utica/Point Pleasant, Niobrara and Bakken. It discusses well gas–oil ratios from IHS Markit and measured or previously published total dissolved solids. Their presence in the public files is unconfirmed. The abstract does not establish a sample-by-sample crosswalk.
- Dissolved organic carbon could be an independently assayed **bulk** covariate if sample keys match. No paired concentrations of individual petroleum contaminants were verified. High salinity and differences among formations limit transfer to natural freshwater. A produced-water EEM cannot establish the presence of a spill in freshwater. Group by well and play where possible and keep replicate scans together.
- ScienceBase item, JSON, bulk download and USGS XML requests returned HTTP 403 on 2026-12-13. The XML format in Data.gov describes metadata. Experimental file types, internal filenames, excitation and emission ranges, units, corrections, exact pairing, missingness, repeats, analytical uncertainty and detection limits remain unverified.

### Optional manual retrieval

1. Open [ScienceBase item 6149db21d34e0df5fb96fb75](https://www.sciencebase.gov/catalog/item/6149db21d34e0df5fb96fb75). Check the DOI and use **Download All** or the [bulk file endpoint](https://www.sciencebase.gov/catalog/file/get/6149db21d34e0df5fb96fb75). Save the ZIP as `data/raw/usgs-produced/P9YYDQ2O.zip` (a local name). Preserve every member name and any separate child files. Reject an HTML error page in place of a ZIP.
2. Save [the file listing](https://www.sciencebase.gov/catalog/item/6149db21d34e0df5fb96fb75?format=json) as `data/raw/usgs-produced/item.json` and [original metadata](https://data.usgs.gov/datacatalog/metadata/USGS.6149db21d34e0df5fb96fb75.xml) as `data/raw/usgs-produced/USGS.6149db21d34e0df5fb96fb75.xml`. Verify each attachment against the listing and any supplied checksums. If bulk download is unavailable, save all listed files under `data/raw/usgs-produced/files/` with their original names.
3. Before writing a separate loader, identify the EEM axes, units, blanks, dilution and correction conventions, the sample-to-well key and the carbon assay table. Require an explicit key for pairing. This release is optional for Stage 1.

## Mercury proxies in the Sacramento–San Joaquin River Delta

Fleck, J. A., Marvin-DiPasquale, M. C., Bergamaschi, B., Windham-Myers, L., Alpers, C. N., Hestir, E., Avouris, D. M., O’Donnell, K., Oros, D. M., Hansen, A., Watanabe, P. T., Sushch, D., De Parsia, E. R., Sturgeon, C. L., Delascagigas, A., Hansen, J. (Chuck), Burau, D. J., Agee, J. L., Kieu, L., Kakouros, E., and Baesman, S. (2023). [High resolution and discrete temporal and spatial water-quality measurements in support of modeling mercury and methylmercury concentrations in surface waters of the Sacramento-San Joaquin River Delta](https://doi.org/10.5066/P9O85MN7). USGS. The [DOI registration](https://api.datacite.org/dois/10.5066/p9o85mn7) lists no associated paper or license. Data.gov marks the files public. Confirm use constraints in the original XML before redistribution. No companion publication was verified.

**Evidence from USGS catalog records only.** The [study description](https://catalog.data.gov/dataset/high-resolution-and-discrete-temporal-and-spatial-water-quality-measurements-in-support-of) covers July 2019 to July 2021, with four primary fixed stations, repeated tidal collections and four seasonal boat campaigns. The [discrete measurements](https://catalog.data.gov/dataset/discrete-sample-surface-water-data-for-the-sacramento-san-joaquin-river-delta) include a CSV of lab and coincident sensor observations from 33 repeatedly sampled sites. Targets include filter-passing and particulate fractions of total mercury and methylmercury. The [spectral release](https://catalog.data.gov/dataset/spectral-data-for-discrete-surface-water-samples-from-the-sacramento-san-joaquin-river-del) describes CSVs with filtered-water Aqualog EEMs (excitation 240–800 nm, emission 250–800 nm), dissolved/colloidal absorbance (239–800 nm) and separate particulate absorption coefficients (350–715 nm).

**Suitability.** This is a candidate for testing indirect associations with water composition. Ordinary fluorescence does not directly identify mercury. Verify shared sample IDs, collection times, fractions and replicate relationships before pairing. Hold out whole sites or campaigns and account for tidal dependence. Site count cannot establish the number of matched samples. The observation counts, join keys, actual grids, intensity and chemistry units, missingness, detection limits, uncertainties and quality flags remain unverified.

**Optional manual acquisition.** The [USGS study page](https://www.usgs.gov/data/high-resolution-and-discrete-temporal-and-spatial-water-quality-measurements-support-modeling) is the original starting point. USGS and ScienceBase returned HTTP 403 for the landing pages, metadata and file requests on 2026-12-13. The following local ZIP names identify the two required downloads. Original CSV member names were unavailable. In each ScienceBase record choose **Download All**, keep the archive intact and save the metadata alongside it.

| Record | Repository location | Metadata to save in the same folder |
|---|---|---|
| [Spectral data](https://www.sciencebase.gov/catalog/item/5f7ce30882ce1d74e7db56e6) · [files](https://www.sciencebase.gov/catalog/file/get/5f7ce30882ce1d74e7db56e6) | `data/raw/usgs-mercury/spectral/5f7ce30882ce1d74e7db56e6.zip` | [USGS.5f7ce30882ce1d74e7db56e6.xml](https://data.usgs.gov/datacatalog/metadata/USGS.5f7ce30882ce1d74e7db56e6.xml) |
| [Discrete samples](https://www.sciencebase.gov/catalog/item/5f45218282ce4c3d122516df) · [files](https://www.sciencebase.gov/catalog/file/get/5f45218282ce4c3d122516df) | `data/raw/usgs-mercury/discrete/5f45218282ce4c3d122516df.zip` | [USGS.5f45218282ce4c3d122516df.xml](https://data.usgs.gov/datacatalog/metadata/USGS.5f45218282ce4c3d122516df.xml) |

If the portal provides individual files, save all of them with original names under the respective directories. Verify the downloads contain measurements before use. Stage 1 has no reader for this release.
