# TCP processing outputs

## Current project status - 2026-12-08

Current-protocol preprocessing/manual review and downstream FC are complete for **PCD 33 participants (132 HC blocks, 792 matrices)** and **TCP 18 participants (72 HC blocks, 432 matrices)**. All 1,224 current matrices passed the completed cohort audit. TCP409/411/413 are complete; no participant remains pending from this cohort. All 58 frozen production scripts retain their approved hashes; processing methods and numerical parameters are unchanged.

The combined reviewed group plots follow reference Step0b 0b.6, with equal four-HC averaging per person, double-centering, equal participant weights, and a shared data-driven color scale. Current plots and participant results remain local. User confirmed cloud upload; local delivery ZIPs and extracted delivery duplicates were deleted on 2026-12-08. The sharing ZIP is not a complete raw/intermediate-data backup.

Old TCP tcp_rank_harmonized and old v1 Filtered/PreICA/Backprojected remain local: archive coverage was not confirmed. Generated waveform caches were deleted only within the recorded completed-review/pilot scope. Rebuild them before reopening affected interactive traces. Earlier dated entries below describe historical states, not current outstanding work.

[Completed cohort audit](../../../auto_fc_pipeline_v2/maintenance/final_cohort_audit_20261208_completed/README.md) | [Current plots and method](../../../auto_fc_pipeline_v2/output/TCP_output/reviewed_group_fc_display/README.md) | [Upload/deletion register](../../../auto_fc_pipeline_v2/maintenance/offload_cleanup_20261208/README.md).


Main v1 TCP output location, reorganized on 2026-11-18. The directory contains Filtered, PreICA, PreICA_QC, ICA, ICA_Figures, ICA_Review and Backprojected outputs, plus recording inventory and block summary files.

The v1 configuration and downstream v2 source references use this directory. This change only relocates files; it does not refit ICA, alter manual decisions or establish completion of TCP protocol harmonization at the time of that historical migration.

Shared review tools, historical TCP pilot records and the TCP404 case remain in the [PCD review workspace](../PCD_output/README.md), which was moved intact. See the [migration audit](../../maintenance/path_migration_20261118/README.md).
# Component-note interpretation clarification — 2026-12-04

User confirmed during TCP414 HC1 review that a question mark does not reverse the preceding comment: `brain?` means retain; `muscle?`, `channel?`, `eye?` and `not brain?` mean exclude. `unsure` still means retain. Explicit non-Other ICLabel categories with probability >=0.9 continue to take precedence; Other at any probability and lower-confidence components follow the note, with blank notes following ICLabel. Always match decisions by component ID, never sorted row position. This clarification governs subsequent reviews; no historical results were changed by this documentation update. Processing methods and numerical parameters remain frozen.



## TCP415 completed - 2026-12-05

All four HC reviews, backprojections, source reconstruction, both FC routes and QC are complete. Methods and parameters unchanged. [Results and checks](outputs/tcp415_review/README.md).

## Initial cohort audit - 2026-12-08 (superseded by completed audit)

All 18 participants have completed four-block manual review and backprojection, including TCP416. Current-protocol FC matrices are present for 15 participants. TCP409, TCP411 and TCP413 still require FC calculation and downstream QC; historical matrices must not substitute for these missing current results. See the [cohort audit](../../../auto_fc_pipeline_v2/maintenance/final_cohort_audit_20261208/README.md). No processing methods or parameters were changed.

## FC gap closed - 2026-12-08

**Audit completed 2026-12-08: PCD 33 participants / 132 HC blocks / 792 matrices; TCP 18 participants / 72 HC blocks / 432 matrices. TCP409, TCP411 and TCP413 downstream FC and QC are now complete. All 1,224 current matrices passed numerical checks; all 58 frozen scripts verified. Processing methods and numerical parameters unchanged.** [Final audit](../../../auto_fc_pipeline_v2/maintenance/final_cohort_audit_20261208_completed/README.md). This supersedes the pending FC status in the earlier audit section.
