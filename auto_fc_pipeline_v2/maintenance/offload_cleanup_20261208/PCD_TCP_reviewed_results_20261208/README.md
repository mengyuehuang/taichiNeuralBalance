# Reviewed PCD + TCP results delivery - 20261208

## Start here

This package contains the current reviewed results for **PCD 33 people** and **TCP 18 people**: 51 participants, 204 HC blocks, and **1,224 individual FC matrix NPZ files** (792 PCD + 432 TCP; 612 per route). Each participant has HC1-HC4, broadband/alpha/beta, and both 14-ROI and 100-parcel routes. Historical comparison matrices are separate and are not counted in 1,224.

1. Open [the main group figure](group_fc_display/FC_group_matrices_leakage_corrected.png), or its [PDF](group_fc_display/FC_group_matrices_leakage_corrected.pdf). TCP is above PCD; alpha left, beta right. All four panels share one data-driven symmetric color scale.
2. [Uncorrected comparison](group_fc_display/FC_group_matrices_uncorrected.png) and [plot method](group_fc_display/README.md) explain the display. The eight group NPZ/CSV pairs preserve numeric group matrices, with participant matrices and labels also in NPZ.
3. `participants/PCDxxx` and `participants/TCPxxx` contain individual FC matrices, exported tables/figures, QC and provenance. See [consolidated QC](qc_summary.csv) for every participant/block/band/route.
4. `documentation/audits/final_cohort_audit_20261208_completed/README.md` records the full-cohort completeness check. `documentation` also contains cohort history and rank/stability registers.
5. `historical_comparisons/PCD_old_new` preserves the existing PCD old/new comparison, including its archived small source matrices. It is not part of the new TCP/PCD primary analysis. [TCP old/new comparison](group_fc_display/comparison_old_new/README.md) and [TCP102/TCP105 upstream audit](group_fc_display/comparison_old_new/change_diagnostics/upstream_102_105.md) are included as supplementary descriptive diagnostics. These do not replace current results or authorize participant exclusions.

## Method and interpretation

Primary individual route: symmetric 14-ROI FC. Secondary route: Schaefer-100 pairwise leakage-corrected FC; group plots use this 100-parcel route. The reference Step0b cell 0b.6 functions are used unchanged: Fisher-z each HC, equal HC1-HC4 average per participant, double-center per participant, equal participant average. The reference EC/EO conditions are replaced by HC1-HC4 as previously agreed. Numeric group matrices contain centered Fisher-z values, not raw r. Color limits use the reference 99th percentile across all four panels and are not fixed to -1/+1. Double-centering is a display step, separate from leakage correction. These figures are descriptive QC, not statistical significance maps, perturbation contrasts or evidence of causation.

Processing methods and numerical parameters are unchanged. TCP409/411/413 FC and QC gaps are closed. TCP411 uses the existing shared-channel/common-inverse policy (AF7 excluded downstream across blocks); its HC4 ICA and reviewed BP are unchanged. The group display is regenerated from all current 51 participants, not historical TCP matrices. Existing 58 frozen production scripts pass hash verification.

PCD exclusions: PCD103/104/107/202/210 per confirmed study notes, PCD211 because only HC1 is available, and PCD108 unavailable locally. Approved two-run combinations: PCD101 HC4, PCD102 HC1 and PCD208 HC4. Acquisitions were processed separately, boundaries preserved and gaps omitted from observations. Each person counts once. PCD101 run01's incomplete TTL code limits timing verification; its approved combination is complete. PCD109 HC4 uses run02 only. Exact included IDs are listed in file_manifest.json and group_fc_display/provenance.json.

Rank and temporal stability are different checks. TCP409 and TCP411 have limited split-half agreement despite full 14-ROI time-series rank; QC does not automatically exclude them. Earlier audit notes about PCD101 note-only CSV differences and the final `resolved` review tables remain documented; no matrices were changed on that basis.

## Contents and portability

This is a **results-sharing package, not a complete processing backup**. Raw EEG, filtered/BP/source time series, ICA models/review workbooks and large anatomical/source-model files remain in the workspace and are not included. Do not delete production data based on this ZIP. Scripts are shared through Git; a copy of this display/package adapter and the reference notebook is included for method traceability, but the package alone cannot rerun EEG preprocessing.

Copied run metadata retains original absolute paths and historical links for provenance; those may not resolve on another computer. Main package links above are relative. `file_manifest.json` lists included files, sizes, source paths and SHA-256. ZIP content is CRC-tested and every file's decompressed SHA-256 checked against the manifest; the ZIP SHA-256 is stored alongside it. No Drive upload is performed.
