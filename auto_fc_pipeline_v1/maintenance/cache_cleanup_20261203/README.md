# Completed-review cache cleanup — 2026-12-03

Removed only generated waveform_data/chunk_*.js from completed PCD208, PCD209, PCD212–PCD220 and TCP101–TCP105, TCP221, TCP402, TCP404, TCP406–TCP409, TCP411 and TCP412 review folders, plus Python bytecode caches. Saved PreICA and backprojected FIF files were verified present for every affected block. All other files within these review folders were checked for unchanged size and modification time before README updates.

Original recordings, review decisions, screenshots, ICA, backprojection, FC matrices, historical results and comparisons remain intact. The deleted JavaScript chunks only support interactive reviewer plotting; regenerate these from saved inputs before using the affected HTML reviewers again. Production scripts and methods were not changed. Historical pilot caches outside these confirmed completed participant review folders were not deleted.

See deleted_files.json for exact paths and sizes, and result.json for freed space and verification counts.
