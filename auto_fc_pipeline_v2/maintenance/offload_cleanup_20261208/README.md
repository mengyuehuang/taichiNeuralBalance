# User-confirmed upload and local cleanup - 2026-12-08

User confirmed upload completion of PCD_TCP_reviewed_results_20261208.zip, PCD_reviewed_results_20261123.zip and a screenshot file named lagancy_matrix_results.zip, and authorized local cleanup.

The two locally identified reviewed-results ZIPs, extracted delivery copies and adjacent checksum files were removed. Their README, file manifest and ZIP SHA256 are preserved in the subfolders here. Both local ZIP hashes matched the saved checksums before removal. Upload confirmation came from the user; cloud bytes were not independently verified. The connected Drive search did not return these files.

The lagancy_matrix_results.zip file was not found locally; its equivalence to legacy_results_20261121.zip cannot be established from its name. The earlier legacy archive was already removed locally in November. No unknown ZIP was deleted based on presumed identity.

Removed only waveform_data/chunk_*.js from completed TCP413-TCP416, the early five_block_pilot_20261030_005542 and old manual_preica_review_404. Relevant saved PreICA files remain, and completed TCP BP files were checked present. Interactive HTML waveforms need regeneration before reuse; decisions, evidence images, ICA, BP and matrices remain intact.

## Old TCP directories retained

The November archive register explicitly left tcp_rank_harmonized and v1 preprocessing records local. Neither reviewed-results ZIP contains the full intermediate files. Without an independently identified later archive covering them, these were NOT deleted:

- auto_fc_pipeline_v2/output/TCP_output/tcp_rank_harmonized (about 18.41 GiB)
- auto_fc_pipeline_v1/outputs/TCP_output/Filtered, PreICA and Backprojected (about 13.38 GiB total)

Production results, raw EEG, all manual decisions, current and historical comparison figures and source scripts are retained. Processing methods and parameters are unchanged. Exact deleted paths/sizes are in deletion_plan.json; completion totals are in result.json. Sizes are logical file bytes, not an independently measured physical disk-space increase.

## Documentation and Git check

Current-status sections in the project/v1/v2/cohort entry READMEs are aligned to PCD33/TCP18 complete and user-confirmed delivery offload. Historical pending entries are explicitly superseded. TCP cohort entry README files are allowed through Git ignore rules; generated results, local inventories and checksums stay ignored. Git-visible files larger than 5 MiB: none. All 58 approved production script hashes verified. Removed 7 regenerated Python bytecode-cache directories (122,011 logical bytes); no production data changed. Conditional-retention old TCP directories remain present.
