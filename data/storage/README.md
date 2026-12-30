# data/storage — Working storage (not versioned)

Home of the data that moves. Its **content is in `.gitignore`**; only the folders are versioned.

| Subfolder | Role |
|---|---|
| `raw/` | Raw data exactly as it arrives (bronze). Immutable. |
| `processed/` | Clean/transformed data (silver). |
| `exports/` | Outputs for external consumption (CSV/Parquet, reports). |
| `mlmodels/` | Artifacts of trained models. |
