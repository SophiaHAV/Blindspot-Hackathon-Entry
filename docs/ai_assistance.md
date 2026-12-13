# AI assistance and provenance

The project owner supplied the research goals, candidate sources, integrity rules and Stage 1 scope. The owner authorized public publication and opted to leave software licensing open for a later decision.

ChatGPT and OpenAI Codex assisted in this development session. Codex and its delegated agents inspected the existing repository, retrieved public records and the available DTU files, read the paper, wrote Python and notebook code, implemented tests, ran the analysis, inspected plots, and prepared documentation and Git commits. A separate automated check parsed the source ODS XML and zipped CSVs independently of the pipeline to verify counts and the three-compound coverage comparison. This was an additional software check, not peer review.

The measurements and associated study belong to the [original researchers](../data/DATA_SOURCES.md). The only synthetic data are isolated test fixtures in [test_inputs.py](../tests/test_inputs.py). They never enter the scientific figures or reports. No external human reviewer, field deployment, new chemical assay, or independent scientific replication is claimed.

Future contributors should retain source citations and license terms, keep authentic incremental Git history, report failures transparently and record subsequent AI-assisted changes. Qualified review of the sample key, censoring conventions, laboratory assumptions and any future validation design is still needed.
