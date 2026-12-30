# Tai Chi / Height Control EEG pipelines

## v3 modularity and mixed-effects analysis - 2026-12-30

[Workflow and inputs](auto_fc_pipeline_v3/README.md) · [Results and figures](auto_fc_pipeline_v3/report.md) · [Statistical appendix](auto_fc_pipeline_v3/report/statistics.md)

v3 uses the reviewed v2 FC matrices from 51 participants across four height-control blocks and two frequency bands. It compares two ways to summarize repeated blocks within each participant, condition and band. Order A computes Newman’s Q after averaging Fisher-transformed FC. Order B computes Q for each block and averages the two scores.

- [Graph construction](auto_fc_pipeline_v3/shared_code/scripts/01_modularity.py) compares seven fixed networks with spectral partitions across five densities (5–25%) for 14 ROIs and 100 parcels.
- [Mixed models](auto_fc_pipeline_v3/shared_code/scripts/02_model.R) test condition, band, group and their interactions with a participant random intercept. [Resampling](auto_fc_pipeline_v3/shared_code/scripts/03_resampling.py) checks the findings with sign flips and label permutations. Each family of 56 tests receives a separate Holm correction.
- The [bilingual dashboard](auto_fc_pipeline_v3/shared_code/scripts/04_dashboard.py), PDF and Markdown report show spring layouts and model results. The [TCP reproducibility comparison](auto_fc_pipeline_v3/shared_code/scripts/tcp_reproducibility.py) runs separately from the modularity models.

**Exploratory finding.** Estimated Q was higher for beta than alpha in all eight models. Only the four 100-parcel band effects survived correction. No condition, group or interaction effect survived correction. The two pipelines differ in both parcellation and leakage correction.

## Additional ID-based group plots - 2026-12-09

[Three-group figures and membership](auto_fc_pipeline_v2/output/demographic_group_fc_display/README.md): Healthy Young Adults (100s), n=21; Healthy Older Adults (200s), n=18; Tai Chi Practitioners (400s), n=12. The same 51 reviewed participants and unchanged individual FC are regrouped using the existing reference display method. Study-qualified IDs remain distinct. Earlier PCD/TCP views are retained. These additional figures are not included in the previously uploaded 20261208 ZIP.


## Current project status - 2026-12-08

Current-protocol preprocessing/manual review and downstream FC are complete for **PCD 33 participants (132 HC blocks, 792 matrices)** and **TCP 18 participants (72 HC blocks, 432 matrices)**. All 1,224 current matrices passed the completed cohort audit. TCP409/411/413 are complete; no participant remains pending from this cohort. All 58 frozen production scripts retain their approved hashes; processing methods and numerical parameters are unchanged.

The combined reviewed group plots follow reference Step0b 0b.6, with equal four-HC averaging per person, double-centering, equal participant weights, and a shared data-driven color scale. Current plots and participant results remain local. User confirmed cloud upload; local delivery ZIPs and extracted delivery duplicates were deleted on 2026-12-08. The sharing ZIP is not a complete raw/intermediate-data backup.

Old TCP tcp_rank_harmonized and old v1 Filtered/PreICA/Backprojected remain local: archive coverage was not confirmed. Generated waveform caches were deleted only within the recorded completed-review/pilot scope. Rebuild them before reopening affected interactive traces. Earlier dated entries below describe historical states, not current outstanding work.

[Completed cohort audit](auto_fc_pipeline_v2/maintenance/final_cohort_audit_20261208_completed/README.md) | [Current plots and method](auto_fc_pipeline_v2/output/TCP_output/reviewed_group_fc_display/README.md) | [Upload/deletion register](auto_fc_pipeline_v2/maintenance/offload_cleanup_20261208/README.md).


## Final reviewed PCD cohort and recording selection (2026-11-23)

Processing and FC matrix calculations are complete for 33 participants, each with all four HC blocks (132 block results). The final cohort excludes PCD103, PCD104, PCD107, PCD202 and PCD210 according to confirmed study notes; PCD211 was excluded by user decision because only HC1 is available. No local raw recordings were found for PCD108; this is a data-availability limitation, not an EEG-quality exclusion. None of these seven IDs is included in the final 33.

Two recordings contributed to one block for three included participants: PCD101 HC4, PCD102 HC1 and PCD208 HC4. All three combination decisions were approved and implemented; they are not pending or provisional processing decisions. Each acquisition was processed separately with boundaries preserved, and valid observations were pooled to calculate one matrix per block and frequency band. Recording gaps contributed no observations. Each participant counts once. PCD101 run01 has an incomplete TTL time code, limiting verification of timing continuity; this evidence limitation remains documented despite the completed combination. PCD109 HC4 used only the second recording (HC4_2), with no combination.

Historical 34-participant Clean BP summaries describe an earlier cohort/version and are not the current reviewed cohort. PCD119, PCD206 and PCD218 have historical quality notes but were reviewed and are included; completion does not erase their QC history.


Repository housekeeping: keep v2's reusable code in `auto_fc_pipeline_v2/shared_code/` and cohort data/results in their respective output workspaces. Put temporary work in a dedicated temporary directory, never loose at the project root. Delete one-off validation/migration scripts and staging files after completion; preserve maintained tests, production code, manual review decisions and concise audit results.

## Pipeline overview

Python/MNE and R research workflow. v1 handles preprocessing, ICA review and cleaned channel-space backprojection (BP). v2 handles source reconstruction, signed time series, functional connectivity (FC), and QC. v3 uses reviewed FC to estimate network modularity and fit mixed-effects models.

- [v1 instructions](auto_fc_pipeline_v1/README.md)
- [Extra pre-ICA review](auto_fc_pipeline_v1/outputs/PCD_output/README.md), including the [TCP404 HC4 case](auto_fc_pipeline_v1/outputs/PCD_output/manual_preica_review_404/README.md)
- [v2 instructions and identity limitations](auto_fc_pipeline_v2/readme.md)
- [PCD Clean BP route](auto_fc_pipeline_v2/output/PCD_output/README.md)
- [v3 instructions and analysis code](auto_fc_pipeline_v3/README.md)

## Earlier v1 and v2 features

- Added an isolated extra pre-ICA review workflow with an interactive waveform viewer, saved human interval decisions, and ICA comparison/topography exports.
- Added shared rank-aware source reconstruction for TCP and PCD, including centered numerical-residue projection and explicit input/output rank checks.
- Added guarded participant/batch runners, resumable progress records, and isolated output versions; the current TCP batch includes the reviewed case previously held from analysis.
- Added waveform/spectrum QC, split-half FC checks, threshold sensitivity analysis, cohort exclusion rules, and regression tests.
- Updated documentation, result paths and Git exclusions. Raw data, references, local configurations and generated results are distributed separately.

## Raw EEG review and next steps

PCD raw reprocessing is complete for the final 33-participant cohort. The following describes the earlier refit history. The epoch-policy comparison of 17 previously fitted PCD blocks identified 15 ICA refits and two reusable fits for the inputs compared. All 15 ICA refits and their component reviews are complete. This comparison covered run01 alone for PCD101 HC4 and PCD102 HC1. The later [multi-run decisions and pooling plan](auto_fc_pipeline_v2/output/PCD_output/README.md#raw-hc-run-selection-and-pooling) were applied to both participants. See the [November 12 comparison](auto_fc_pipeline_v2/output/PCD_output/raw_review_fc_diagnostics.md#november-12-combined-runs) for the remaining stability flags. The 72 TCP blocks have now completed review under the same upstream policy. The five-block TCP pilot remains experimental.

## Historical results (superseded by the current audit above)

TCP rank harmonization is complete for **18 participants / 72 HC blocks**, including TCP404. Both routes contain **216 matrices** each. Numerical checks passed; updated waveform/stability QC and combined group summaries remain outstanding. Completion is not formal statistical approval.

PCD has 35 historical rank-corrected participant outputs; the historical inclusion policy left **34 selected participants / 131 available blocks** after removing PCD107 from that historical set. Other explicit exclusions were already absent from the computed cohort. PCD119/206/218 remain quality-review cases. Do not count historical excluded files as current eligible results. PCD101, PCD203, and PCD213 are confirmed to be three distinct participants. Count each separately despite the shared GLOBAL_ID 1012 in the master sheet. Keep study-qualified IDs when comparing TCP and PCD.

## Canonical local paths

| Purpose | Path from repository root |
| --- | --- |
| Raw TCP data | `data/TCP_EEG_sync-selected/` |
| Raw/provided PCD archive | `data/VRHCT_CleanData-selected/` |
| Production v1 reviews, ICA, BP | `auto_fc_pipeline_v1/outputs/TCP_output/` |
| Isolated extra-review experiments | `auto_fc_pipeline_v1/outputs/PCD_output/outputs/` |
| TCP404 review evidence and snapshots | `auto_fc_pipeline_v1/outputs/PCD_output/manual_preica_review_404/outputs/` |
| Completed harmonized TCP FC | `auto_fc_pipeline_v2/output/TCP_output/tcp_rank_harmonized/outputs/<id>/` |
| Historical PCD rank-corrected FC | `auto_fc_pipeline_v2/output/PCD_output/rank_corrected/outputs/PCD<id>/` |
| Filtered historical QC view | `auto_fc_pipeline_v2/output/PCD_output/rank_corrected/qc_validation/selected_cohort/` |
| Older TCP FC (historical only) | `auto_fc_pipeline_v2/output/TCP_output/corrected/` |
| New runs using the v2 example config | `auto_fc_pipeline_v2/output/TCP_output/new_rank_corrected_runs/` |
| v3 private analysis tables, dashboard and PDF | `auto_fc_pipeline_v3/output/` |
| v3 aggregate report, appendix and figures | `auto_fc_pipeline_v3/report.md` and `auto_fc_pipeline_v3/report/` |

The five extra-review pilot ICA fits do not replace production BP or FC until their manual reviews and backprojection are finalized. The historical QC view has not been recomputed against the harmonized TCP output.

## Setup and entry points

### v3 from reviewed v2 matrices

Restore the [private inputs](auto_fc_pipeline_v3/README.md#reproduce-the-analysis) and install R with nlme. Run the following from the repository root.

```powershell
python -m pip install -r auto_fc_pipeline_v3/requirements.txt
python auto_fc_pipeline_v3/run.py
```

The [runner](auto_fc_pipeline_v3/run.py) refreshes the local outputs and aggregate report. Use `--analysis-only` to stop after resampling, `--reports-only` to reuse existing analysis tables, or `--tcp` to add the optional TCP comparison.

### v1 and v2

Use an EEG Python environment with the dependencies in each pipeline's `requirements-colab.txt`. Run commands from this repository root. Copy v1 `config.example.json` to `config.local.json` and set local raw/output/montage paths. Local configs, references and data are intentionally absent from Git; restore them separately before analysis.

```powershell
python auto_fc_pipeline_v2/shared_code/scripts/run_participant.py 101 --config auto_fc_pipeline_v2/config.hc_corrected.example.json
```

The v2 example enables the corrected data-relative rank policy. Its fresh output directory protects both historical and completed harmonized results. Copy it to a local config for different paths. Relative paths in configs directly inside `auto_fc_pipeline_v2` resolve from the repository root; configs elsewhere currently use their containing directory. Generated run configs use absolute paths and must be regenerated after relocating the project.

The case-specific `scripts/run_tcp_rank_harmonized.py --run` is a guarded resume tool for the existing local cohort and requires the previous TCP outputs/configs. It is not a fresh-clone setup command. Source code hashes protect its existing run from resuming with different numerical code.

HC1/HC4 are non-perturbation; HC2/HC3 are perturbation. The 14-ROI symmetric and 100-parcel pairwise estimators are different methods. v2 uses the 100-parcel route for visualization and QC. v3 also uses it for exploratory sensitivity analyses. Current HC data are not the reference EC/EO dataset.

## Git versus Google Drive

**Git:** Python and R source, HTML viewer templates, tests, dependency lists, example configs, cohort policy and README files. The participant policy is a processing rule with workbook provenance, not a generated result.

The v3 aggregate Markdown report and SVG figures are visible to Git. Review them for release before pushing. Keep the entire `auto_fc_pipeline_v3/output/` directory local, including participant tables, individual examples and interactive exports.

**Local / separate Drive:** raw data, `references/`, all `outputs/`, PCD `inputs/`, `validation/`, `qc_validation/`, logs, run status, generated manifests/configs, arrays, images and review workbooks. `.gitignore` covers these even when nested. Ignoring never deletes local files. Output links in READMEs work only after the separate result archive is restored.

For result review, upload each included participant's complete `04_static_fc/` folder with its participant and study/version folders intact, plus the relevant README, actual run config, cohort policy, status and source-rank audit. Keep the complete outputs and manual decisions in the separate archive for reproducibility. Do not upload only PNGs or mix TCP and PCD numeric IDs. PCD exclusions apply even when their historical result files exist.

Before committing, inspect `git status --short` and `git diff --cached --name-only`. No Git push or Drive upload is performed automatically.

Single-block ICA fits store all figures directly in the fit’s `ICA_Figures/` directory. For example, the PCD refit review uses `PCD101/HC1/ICA_Figures/`. Shared output roots containing multiple recordings use `ICA_Figures/<participant>/<HC>/`.

## Reviewed PCD delivery (2026-11-23)

The local Google Drive sharing package is `deliverables/PCD_reviewed_results_20261123.zip` with a SHA-256 sidecar. It includes 33 participants / 132 HC blocks / 792 individual FC NPZ matrices, complete FC exports, group figures, QC records and historical comparison materials. It excludes raw EEG and large processing intermediates, and is not a complete processing backup. Delivery policy: keep only one release per calendar date, comprising one folder, one ZIP and its SHA-256 sidecar. After a replacement is verified, remove that date's superseded files; do not accumulate original/updated/final releases. Ask the user if the authoritative version is unclear. The retained November 23 release is `PCD_reviewed_results_20261123`. The exporter hashes copied files and CRC-tests the ZIP. Upload is manual.

Git ignores delivery/archive folders, generated group reports, PDF/Office exports and machine-specific maintenance JSON inventories. Source scripts, templates, tests and README files remain visible. Git status contains prior directory relocations; include both removed old paths and new source paths when committing the migration. No automatic commit or push was performed.

## Delivery offload - 2026-12-08

User confirmed cloud upload of the reviewed results ZIPs. Local ZIPs and extracted delivery duplicates were removed; production matrices and plots remain local. Recovery inventories and checksums: auto_fc_pipeline_v2/maintenance/offload_cleanup_20261208/. Old TCP intermediate outputs remain local because archive coverage was not established.
