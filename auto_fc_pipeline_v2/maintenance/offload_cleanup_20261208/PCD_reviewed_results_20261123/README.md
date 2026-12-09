# Reviewed PCD results delivery

33 participants; 132 HC blocks; 792 individual FC matrix NPZ files (396 per route).

- `participants/PCDxxx/04_static_fc`: complete individual FC exports, CSVs and summary figures; broadband, alpha and beta; HC1-HC4.
- `participants/PCDxxx/quality_review`: temporal split-half metrics and retained-waveform/PSD figures.
- `participants/PCDxxx/run_metadata` and `source_model_audit`: available run configs, provenance, validation and rank records.
- `group_fc_display`: reviewed alpha/beta group figures, numeric matrices, old/new matched comparison, and 262 small historical input matrices used to reproduce the comparison.
- `documentation`: cohort policy, processing history and rank/stability register. Historical local links/paths in copied metadata are provenance and may not resolve on another computer.

Primary route: symmetric 14-ROI FC. Schaefer-100 pairwise FC and group plots are descriptive visualization/QC. Group plots use Fisher z per HC, equal four-HC mean per participant, reference double-centering, then equal participant mean. PCD211 is excluded because it has only HC1. PCD103/104/107/202/210 are excluded by documented policy; PCD108 is unavailable in the local raw manifest.

Two recordings were combined for PCD101 HC4, PCD102 HC1 and PCD208 HC4. These approved combinations are complete: acquisitions were processed separately, recording boundaries preserved and gaps excluded from observations. PCD101 run01 has an incomplete TTL time code, limiting timing-continuity verification, not processing completion. PCD109 HC4 uses only HC4_2. Each participant counts once.

This is a results-sharing package, not a complete processing backup: raw EEG, cleaned time series, ICA fits/review workbooks and large source-model files remain in the main workspace and are not included. Do not delete production inputs based on this package alone. Scripts are shared separately through Git.

`file_manifest.json` contains copied-file SHA-256 hashes and original paths. The ZIP is CRC-tested after creation, and its SHA-256 is written alongside it. No Drive upload is performed by this script.
