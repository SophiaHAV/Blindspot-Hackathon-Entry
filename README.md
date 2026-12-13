# AeroChemical

**Blind Spot Hackathon · Stage 1 · Aquatic fluorescence**

AeroChemical investigates optical water monitoring for places where sampling is difficult, including Ukraine and Sudan. This Python pipeline pairs laboratory fluorescence with independently measured chemical concentrations from one groundwater plume in Grindsted, Denmark.

[Seven figures](results/README.md) · [Quality report](results/quality.md) · [Processed data](data/processed/dtu-28106633-v1/) · [Stage 1 report](docs/stage1_report.md)

## Findings and limitations

An excitation–emission matrix (EEM) records fluorescence at each combination of illumination and emission wavelengths. All 140 EEMs matched the chemistry spreadsheet by exact sample ID.

| Measurement | DTU release |
|---|---|
| EEM grid | 82 emission rows (330.7–598.7 nm) × 71 excitation columns (240–450 nm) |
| Fluorescence | 140,939 of 815,080 cells missing. Intensities are in Raman units (R.U.) |
| Chemistry | 549 numeric concentrations (µg/L) across 121 samples and 10 of 13 analytes |
| Field sensor | 80 readings in millivolts |

At 255 nm excitation and 340.4 nm emission, median fluorescence was **36.46 R.U.** for the 78 samples with reported sulfanilic acid, sulfanilamide and sulfaguanidine concentrations, versus **0.20 R.U.** for the other 62. Requiring all three values could underrepresent weak signals. The reasons for blank cells are unknown.

![Fluorescence distributions by availability of the three concentrations](results/figures/07_coverage.png)

The [study](https://doi.org/10.1016/j.chemosphere.2024.144009) reports possible sample mislabeling. Repeated sampling identifiers also raise questions about independence. These observations cannot establish pollutant specificity, water safety or remote detection capability. See [limitations](docs/limitations.md) and [next steps](docs/development_roadmap.md).

## Run in Google Colab

Open the [notebook](https://colab.research.google.com/github/SophiaHAV/Blindspot-Hackathon-Entry/blob/main/notebooks/01_dataset_exploration.ipynb) and choose **Runtime → Run all**. The setup cell downloads the repository and installs dependencies. A CPU runtime is sufficient. Change `sample_id` or `excitation` in section 3 to inspect another measurement. Save results before disconnecting.

## Run locally

Use Python 3.10 or newer (tested on 3.12). Extract the [project ZIP](https://github.com/SophiaHAV/Blindspot-Hackathon-Entry/archive/refs/heads/main.zip) and open a terminal in the folder containing this README, or clone with Git.

```bash
git clone https://github.com/SophiaHAV/Blindspot-Hackathon-Entry.git
cd Blindspot-Hackathon-Entry
```

Create and activate a virtual environment on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, use Command Prompt.

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
```

Install the package, regenerate the outputs and run the offline tests.

```bash
python -m pip install -r requirements.txt -e .
python -m aerochemical
python -m pytest -q
```

Expect **140 exact sample matches, 121 with numeric chemistry** and **32 passing tests**. The pipeline rewrites generated files in `data/processed/` and `results/`. For the tested Linux Python 3.12 versions, use `python -m pip install -c constraints-tested.txt -r requirements.txt -e .` for the install step.

The original DTU files are included and verified by SHA-256. Run `python -m aerochemical --download` to fetch missing files. The [source guide](data/DATA_SOURCES.md) covers checksum failures and the two USGS releases excluded after HTTP 403 download errors.

See [methods, sample lookup and data formats](docs/methodology.md) and [scientific background](docs/scientific_background.md). For local notebook use, run `python -m pip install jupyterlab` then `python -m jupyterlab notebooks/01_dataset_exploration.ipynb`.

## Attribution

Laila Vinther and colleagues released [DTU Data v1](https://doi.org/10.11583/dtu.28106633.v1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original files are unchanged. AeroChemical produced the exports, summaries and figures. No software license has been selected.

ChatGPT and OpenAI Codex assisted with research, code, tests, figures, documentation and verification. See the [assistance record](docs/ai_assistance.md).
