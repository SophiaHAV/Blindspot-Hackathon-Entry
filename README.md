# AeroChemical

**Blind Spot Hackathon · Stage 1 · Aquatic fluorescence**

Water monitoring can become difficult long after a conflict leaves the headlines. AeroChemical asks whether simpler optical measurements could eventually help screen water for pollution in places with limited access, including Ukraine and Sudan. This first experiment uses **real groundwater samples from Denmark** to check what evidence is available before designing an instrument.

[Open in Google Colab](https://colab.research.google.com/github/SophiaHAV/Blindspot-Hackathon-Entry/blob/main/notebooks/01_dataset_exploration.ipynb) · [Explore seven figures](results/README.md) · [Read the quality report](results/quality.md) · [Download the project ZIP](https://github.com/SophiaHAV/Blindspot-Hackathon-Entry/archive/refs/heads/main.zip)

## What worked

The Python pipeline reads laboratory excitation–emission matrices (EEMs), verifies their wavelength axes and units, matches chemical measurements by exact sample ID, and exports the measurements and a quality audit. An EEM shows how fluorescence changes with **both** the wavelength used to illuminate the sample and the wavelength observed.

| Verified in the DTU files | Result |
|---|---|
| Matched EEMs and spreadsheet rows | 140 of 140, collected in one groundwater plume |
| Grid per sample | 82 emission rows, 330.7–598.7 nm × 71 excitation columns, 240–450 nm |
| Fluorescence | Source-corrected Raman units (R.U.), 140,939 of 815,080 cells missing |
| Chemical concentrations | 549 numeric entries in µg/L across 121 samples. 10 of 13 analyte columns have values |
| Field sensor | 80 readings in millivolts, separate from laboratory fluorescence |
| Automated checks | 32 tests passed, including comparison with every original EEM cell |

**Which samples would we lose by requiring complete chemistry?** Only 78 samples had values for all three compounds studied together by Vinther et al. At 255 nm excitation and 340.4 nm emission, median fluorescence was 36.46 R.U. in those 78 samples and 0.20 R.U. in the other 62. Training only on the first group could leave weak fluorescence poorly represented. We do not know why individual chemistry cells were blank.

![The same EEM measurement in two groups defined by chemistry availability](results/figures/07_coverage.png)

This is a data coverage finding. It does not demonstrate pollutant identification, water safety, or airborne or orbital detection. The source paper also discusses possible sample mislabeling. Exact ID matches cannot resolve that issue.

## Try it without installing anything

1. Open the [Colab notebook](https://colab.research.google.com/github/SophiaHAV/Blindspot-Hackathon-Entry/blob/main/notebooks/01_dataset_exploration.ipynb). A free CPU runtime is sufficient.
2. Choose **Runtime → Run all**. The first cell gets this repository, including the three DTU files, and installs the Python dependencies. The next cell validates the inputs and runs the pipeline. The printed revision identifies the code you used.
3. In section 3, try changing `sample_id` to `"DP10d80s02"` or `excitation` to `345`. Rerun the selection and plotting cells. Choose a value from the measured grid.
4. To see all seven figures in the notebook, set `show_figures = True` in the last cell and rerun it. Use Colab's **Files** panel to save anything you want to keep before disconnecting. Changes in that runtime are temporary.

The notebook was executed in a local Jupyter kernel. The hosted Colab service was not used for testing. The [checked-in results](results/) are also readable without running code or signing in.

## Run on your computer

Use Python 3.10 or newer. Python 3.12 was tested. Download and extract the [project ZIP](https://github.com/SophiaHAV/Blindspot-Hackathon-Entry/archive/refs/heads/main.zip) and open a terminal in the folder that contains this README. If you use Git, the following alternative also includes the full development history.

```bash
git clone https://github.com/SophiaHAV/Blindspot-Hackathon-Entry.git
cd Blindspot-Hackathon-Entry
```

Create an isolated Python environment. On macOS or Linux use the following commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows use Command Prompt.

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
```

On either system, run these commands from the project folder with the environment activated.

```bash
python -m pip install -r requirements.txt -e .
python -m aerochemical
python -m pytest -q
```

The install command adds the libraries and makes the code in `src/` importable. The run should print **140 exact sample matches, 121 with numeric chemistry**. It rewrites the generated files under `data/processed/` and `results/`. Keep personal edits elsewhere. The tests use temporary directories and need no network.

Inspect one real measurement and all its available concentrations.

```bash
python scripts/inspect_sample.py DP10d112s02 --excitation 255 --emission 340.4
```

You should see approximately **90.95 R.U.** The word `blank` means no numeric result was reported. To run the notebook locally, install Jupyter with `python -m pip install jupyterlab` and run `python -m jupyterlab notebooks/01_dataset_exploration.ipynb`.

### Getting the data and reproducing the run

The three original [DTU v1 files](data/raw/dtu-28106633-v1/) are included. **No separate data download is needed.** Every run checks SHA-256 before parsing. To fetch missing files from Figshare, run `python -m aerochemical --download`. If an existing file fails verification, preserve that copy for inspection. Follow the [source and recovery guide](data/DATA_SOURCES.md) for exact names and links.

The standard installation uses compatible package ranges. To use the tested Linux Python 3.12 dependency versions, install with `python -m pip install -c constraints-tested.txt -r requirements.txt -e .` in a new environment. Different plotting libraries or fonts can alter PNG rendering. The tests check the numeric arrays, missing values, chemistry, sample order and repeatability of exports.

## Where to look

| Output | What to inspect |
|---|---|
| [Data quality report](results/quality.md) and [JSON](results/quality.json) | Analytes, units, ranges, blanks, missing cells, repeated prefixes, source hashes and review flags |
| [Figure gallery](results/README.md) | EEM heatmaps, emission profiles, distributions, missingness and exploratory chemical comparisons |
| [Sample table](data/processed/dtu-28106633-v1/samples.csv) | IDs, archive paths, potential groups, sensor readings, missingness and inspection values |
| [Concentration table](data/processed/dtu-28106633-v1/concentrations.csv) | All 1,820 sample–analyte rows, including numeric zeros and explicit blanks |
| [EEM archive and missing counts](data/processed/dtu-28106633-v1/) | NumPy arrays ordered by sample, emission, excitation, plus a CSV of missing counts per wavelength pair |
| [Python package](src/aerochemical/) and [tests](tests/) | Parsers, checks, standardized exports, report generation, plots and offline tests |

## Scientific scope and next decision

The Danish release was selected because we could verify real EEMs and independently measured chemistry on the same sample IDs. USGS records on produced waters and mercury were investigated, but the experimental downloads returned HTTP 403 here. Their measurements are excluded. Produced water cannot stand in for a petroleum spill in freshwater. Ordinary fluorescence could only act as an indirect proxy for mercury.

**Before Stage 2**, clarify detection limits, blanks, possible sample mislabels and the physical meaning of repeated sampling identifiers. Seek an independent site or campaign. Only then evaluate an interpretable retrieval baseline with held-out groups. No retrieval model, channel optimization or instrument simulation is implemented.

[Scientific background](docs/scientific_background.md) · [Methods and data dictionary](docs/methodology.md) · [Limitations](docs/limitations.md) · [Roadmap and CALIGOLA](docs/development_roadmap.md) · [Stage 1 report](docs/stage1_report.md)

## Attribution, licensing and AI assistance

Measurements come from Laila Vinther and colleagues, [DTU Data v1](https://doi.org/10.11583/dtu.28106633.v1), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The release files are unchanged. The conversion, summaries and figures are AeroChemical adaptations. See [full data credits](data/DATA_SOURCES.md) and the [associated Chemosphere paper](https://doi.org/10.1016/j.chemosphere.2024.144009).

**Software licensing remains undecided.** The data license applies to the source measurements. Public visibility does not grant a software reuse license.

ChatGPT and OpenAI Codex assisted with research, programming, tests, figures, documentation and verification. [The assistance record](docs/ai_assistance.md) explains what was automated and what still needs scientific review.
