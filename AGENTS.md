# Working on AeroChemical

- Keep this stage limited to inspection of measured aquatic fluorescence. Keep test fixtures under tests and out of scientific outputs.
- Never overwrite or edit original downloads. Pin versions, document provenance, verify checksums and put each release in a separate directory.
- Use matrices with emission on rows and excitation on columns. Check units, grid, dimensions and one-to-one sample keys before joining. Never guess ID equivalence.
- Preserve missingness, numeric zeros, negative corrected signals and intensity scale. Describe any new transformation and its physical justification. Avoid inferring sample independence from file counts.
- Run `python -m pytest` and, with the verified files, `python -m aerochemical`. Inspect updated figures and the quality report. Commit in small, descriptive steps. Document AI assistance.
- Keep prediction, instrument design and simulation out of Stage 1. Do not infer chemical specificity, field sensitivity or cost from these observations.
