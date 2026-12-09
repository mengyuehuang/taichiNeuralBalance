# TCP results and shared diagnostic summaries

## Current project status - 2026-12-08

Current-protocol preprocessing/manual review and downstream FC are complete for **PCD 33 participants (132 HC blocks, 792 matrices)** and **TCP 18 participants (72 HC blocks, 432 matrices)**. All 1,224 current matrices passed the completed cohort audit. TCP409/411/413 are complete; no participant remains pending from this cohort. All 58 frozen production scripts retain their approved hashes; processing methods and numerical parameters are unchanged.

The combined reviewed group plots follow reference Step0b 0b.6, with equal four-HC averaging per person, double-centering, equal participant weights, and a shared data-driven color scale. Current plots and participant results remain local. User confirmed cloud upload; local delivery ZIPs and extracted delivery duplicates were deleted on 2026-12-08. The sharing ZIP is not a complete raw/intermediate-data backup.

Old TCP tcp_rank_harmonized and old v1 Filtered/PreICA/Backprojected remain local: archive coverage was not confirmed. Generated waveform caches were deleted only within the recorded completed-review/pilot scope. Rebuild them before reopening affected interactive traces. Earlier dated entries below describe historical states, not current outstanding work.

[Completed cohort audit](../../maintenance/final_cohort_audit_20261208_completed/README.md) | [Current plots and method](reviewed_group_fc_display/README.md) | [Upload/deletion register](../../maintenance/offload_cleanup_20261208/README.md).


## Archive availability and dependencies (2026-11-21)

See the [persistent archive register](../../maintenance/archive_plan_20261121/README.md) for all 38 directory mappings and recovery dependencies. Current reviewed PCD, completed TCP and report comparisons remain local. Archived files are unnecessary for reading these current results, but can be required for historical reruns/audits. User confirmed upload completion on 2026-11-22; the local archive and ZIP were deleted as authorized. Remote integrity was not independently verified. The register is kept outside the archive so it remains available after cloud offload.

## Cloud offload and local deletion — 2026-11-22

User confirmed the upload completed and authorized deletion. The local legacy_results_20261121 directory and ZIP were deleted. Observed disk free-space increase: 94.00 GiB. Before deletion, ZIP entries covered all 6,997 inventoried data files at expected uncompressed sizes; full CRC and remote cloud integrity were not independently checked. Exact mappings, the copied archived file inventory and offload_20261122.json remain in the local maintenance register. Download and extract the cloud archive before restoring historical paths. Current reviewed PCD, current TCP and local report comparisons remain available.


## TCP415 completed - 2026-12-05

All four HC reviews, backprojections, source reconstruction, both FC routes and QC are complete. Methods and parameters unchanged. [Results and checks](outputs/TCP415_epoch_union_20261205/README.md). TCP416 was subsequently completed on 2026-12-07; see the entry below.


## TCP416 completed - 2026-12-07

All four HC reviews, backprojections, source reconstruction, 24 FC matrices and QC are complete. Methods and parameters unchanged. All four signed 14-ROI retained time series have rank 14/14. Split-half r >=0.5: 3/12 for 14 ROI and 0/12 for 100 parcels. This exploratory QC is not an automatic exclusion rule. [Results and checks](outputs/TCP416_epoch_union_20261207/README.md).


## TCP old/new comparison - 2026-12-08

[Matched 18-participant comparison](reviewed_group_fc_display/comparison_old_new/README.md) uses historical tcp_rank_harmonized and current reviewed matrices. Old/new group edge r is 0.906 (alpha) and 0.901 (beta). Participant-split medians decrease from 0.843 to 0.763 and 0.880 to 0.823 respectively. Group structure remains similar, but group reproducibility is lower by these descriptive metrics; this neither proves worse denoising nor establishes improvement. Production methods, parameters and matrices are unchanged. This supplementary comparison is included in the updated combined delivery ZIP.

## Delivery offload - 2026-12-08

User confirmed cloud upload of the reviewed results ZIPs. Local ZIPs and extracted delivery duplicates were removed; production matrices and plots remain local. Recovery inventories and checksums: auto_fc_pipeline_v2/maintenance/offload_cleanup_20261208/. Old TCP intermediate outputs remain local because archive coverage was not established.
