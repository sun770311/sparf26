# Archived ARC-Challenge and HotpotQA pipeline

This archive preserves the previous counterfactual-replay study. The original study documentation and results interpretation remain in [README.md](README.md), including the outstanding Llama answer-review flags. No new study implementation is included.

## Running the archived pipeline

Run all commands from this directory so the original relative config, data, and run paths continue to resolve:

```bash
cd archive
python -m pip install -e ".[dev]"
python -m pytest -q
crp pilot --config configs/smoke_mock.yaml
```

Real model runs use the original API key environment variables and require API credits. Install the archived package again if an earlier editable installation pointed at the repository root.

## Preserved materials

- `src/`, `scripts/`, `tests/`, `pyproject.toml`: pipeline, utilities, regression checks, and dependencies.
- `configs/`: all model, fixed-judge, and mock configurations.
- `data/`: original HotpotQA source and complete frozen v1 curation, including every file required by its checksum manifest.
- `annotations/`: human audits, compact answer reviews, item selections, curation decisions, and provenance.
- `results/`: final reports, estimates, event-level effects, validation summaries, and figures for all six ARC/HotpotQA model pilots.
- `runs/`: nonduplicate processed screening, trajectories, events, replay responses, judgments, and command provenance needed to inspect or reanalyze the pilots.

API response caches, verbose replay branches, obsolete review workspaces, backup sheets, timing logs, and duplicate snapshots were excluded. Their temporary recovery location and exact file list are recorded in `inventory.json`; temporary recovery storage is not a durable backup. The complete frozen curation retains its raw judgments because the loader verifies them. Original provenance records and their historical paths were preserved verbatim; commands should use this directory as their working directory. Regenerating API outputs may incur fresh requests because caches were omitted.

`inventory.json` records SHA-256 hashes and sizes of every retained original file. Large source data and run artifacts remain ignored by Git, as before; they are present locally and must be backed up separately when transferring the archive.
