# Reviewed FC grouped by subject-ID hundreds — 2026-12-09

This additional view reorganizes the same 51 reviewed participants: Healthy Young Adults (100s), n=21 (PCD 16 + TCP 5); Healthy Older Adults (200s), n=18 (PCD 17 + TCP 1); Tai Chi Practitioners (400s), n=12 (TCP 12). `participant_groups.csv` lists every member. Study prefixes are retained: PCD101 and TCP101 are different participants. PCD101, PCD203 and PCD213 are also distinct participants; the previously incorrect global IDs are not used to merge them.

The grouping follows the requested ID-based categories. Local reference demographics support the age grouping; `Participant Experience - TCOA 401-416.xlsx`, sheet `Participant Experience (TC)_EEG`, documents Tai Chi experience for all 12 included 400-series participants. The word Healthy follows the requested cohort label, not a new medical eligibility assessment.

Main plot: `FC_three_groups_leakage_corrected.png` / `.pdf`. Companion: `FC_three_groups_uncorrected.png` / `.pdf`. Rows are 100s, 200s, 400s; columns are alpha, beta. A shared symmetric 99th-percentile color limit covers all six panels within each figure. Extremes saturate in color only; numeric values are retained.

The reference method is unchanged: Fisher z per HC, equal average of HC1-HC4 per participant, reference double-centering per participant, equal participant mean within group. Parcel order is LH/RH and seven networks. No EEG processing, exclusions, ICA, source reconstruction, individual FC, or processing parameters changed. All 1,224 audited matrix hashes and 58 frozen scripts were checked. The 204 cached participant display matrices were independently reconstructed from audited FC inputs and matched before regrouping.

Twelve NPZ/CSV group pairs contain alpha/beta for three groups and corrected/uncorrected versions. NPZ includes participant display matrices, IDs, labels and color limits. Diagonals are intentionally masked. These are descriptive centered Fisher-z display matrices, not raw r or significance tests; demographic categories and source study are different classifications.

Earlier PCD/TCP plots and comparisons remain in `../TCP_output/reviewed_group_fc_display/`. The uploaded 20261208 ZIP predates this regrouping and does not contain these additional figures. This folder is the standalone supplemental result; no earlier archive has been silently replaced.
