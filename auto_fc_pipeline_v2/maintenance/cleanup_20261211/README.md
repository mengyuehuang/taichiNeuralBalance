# Cache cleanup - 2026-12-11

Removed three regenerable Python/Numba cache files, 63,693 logical bytes. No remaining waveform_data/chunk_*.js files were found in the workspace inventory. Current participant results, three-group figures, historical comparisons, source data and production scripts were retained.

Old TCP tcp_rank_harmonized and v1 Filtered/PreICA/Backprojected remain protected because archive coverage is still unconfirmed (see ../offload_cleanup_20261208/README.md). FC_review_17participants_2026-10-13.zip (103,920,729 bytes) was retained: its 1,310 members were not found at the expected local outputs paths, so complete local duplication was not established. No cloud archive was newly verified in this check.
