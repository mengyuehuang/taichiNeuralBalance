# Final cohort audit - 2026-12-08

> Follow-up: the three missing TCP FC runs were completed and the full cohort rechecked. See the [completed audit](../final_cohort_audit_20261208_completed/README.md). The initial findings below are preserved as history.

## Outcome

The requested 33-PCD / 18-TCP current-protocol collection is NOT yet complete. This audit did not alter processing scripts, numerical parameters, review decisions, backprojections or matrices, and did not start missing FC calculations.

| Cohort | Expected participants | Current FC participants | HC blocks with FC | Current matrices | Missing matrices |
|---|---:|---:|---:|---:|---:|
| PCD | 33 | 33 | 132 | 792 | 0 |
| TCP | 18 | 15 | 60 | 360 | 72 |

Counts include four HC blocks, three bands (broadband, alpha, beta), and two routes (14 ROI and 100 parcels): 24 matrices per participant. TCP409, TCP411 and TCP413 have all four reviewed backprojections but no current epoch-union FC run. Their participant README files explicitly leave FC and downstream QC pending. Historical TCP results must not substitute for these 72 missing matrices. The next action is to run their existing downstream pipeline under the frozen protocol, then repeat the inventory before updating cohort figures or delivery packages.

## Matrix and provenance checks

- All 1,152 present matrices have the expected HC/band/route identity, dimensions, symmetry, finite off-diagonal values and correlation bounds. No missing or duplicate expected combination within the 48 available runs.
- All 189 single-acquisition current FC inputs are byte-identical to their recorded backprojection sources. Recorded source hashes match where supplied.
- Three combined inputs (PCD101 HC4, PCD102 HC1 and PCD208 HC4) match their two source recordings sample by sample in order. Channel order and total sample counts match; BAD/EDGE boundary annotations are present. No recording-gap samples were added.
- PCD102 HC1 run01 is routed through the earlier raw-pilot input copy. Its current saved PreICA, ICA and review list were independently located in the v1 HC1 reviewed_fit directory for the backprojection check; the pilot name alone was not treated as evidence of obsolete processing.
- All 264 alpha/beta 100-parcel matrices referenced by the current PCD group display provenance have hashes matching the canonical current participant files. This audit did not regenerate figures or revalidate the uploaded ZIP.
- Backprojection verification covers 207 acquisitions: 204 participant/HC combinations plus three additional runs. For each acquisition, independently reapplied the saved ICA and recorded exclusions to 1,000-sample windows at the start, middle and end. All matched after the exceptions below were resolved. Channel order and all annotation onsets, durations and descriptions match saved PreICA. This is a numerical spot-check, not a full-sample reconstruction of all 207 backprojections or a re-execution of source reconstruction/FC.

## Review-record discrepancies

1. PCD101 HC1 and HC2: Excel contains 6 and 12 additional reviewer1 notes respectively that are blank in CSV. Component IDs and exclusion flags agree. The saved backprojection matches the exclusion list. No evidence here of a matrix requiring recalculation, but the notes should be synchronized before reusing these review files.
2. PCD101 HC4 run02 and PCD102 HC1 run02: the top-level review CSVs are stale. The final lists are in `ICA_Review/resolved/`. Reapplying those resolved lists reproduces the saved backprojection; reapplying the top-level lists does not. Do not rerun these blocks using the stale top-level tables. This audit preserves both sets rather than silently rewriting historical review records.
3. PCD111 HC4: a strict absolute-only 1e-9 V check flagged an initial difference. The largest difference was 7.44e-9 V; window-normalized relative error was at most 3.25e-8, compatible with float32 serialization. It passes the relative 1e-6 check. No changed exclusion list was needed.

## Methods and parameters

All 58 files in the TCP protocol-freeze inventory match their expected SHA-256, including the recorded authorized entry/path adaptation. No processing script was modified in this audit.

Across the 48 available FC run configurations, core source/FC numerical settings agree: eLORETA; fsaverage/ico5; SNR 3; loose 0.2; depth 0.8; mindist 5; shrunk/empirical covariance; one inverse per participant; data-relative rank tolerance 1e-6; Schaefer-100/7-network mean_flip; alpha 8-12 Hz and beta 13-30 Hz; fourth-order SOS IIR; 2 s edge trim; envelope rates 10 Hz for symmetric and 8 Hz for pairwise correction. Identified differences are input paths/patterns, cohort naming, channel masks, and the PCD101/102 forward-cache paths. The source script checks cached-forward channel compatibility.

The actual ICA-run configs agree on the core filtering and ICA numerical settings, including Extended Infomax, seed 97, decimation 3, 0.99 PCA variance with the same retry/minimum policy, and average-reference handling. Channel masks differ by approved review decision. Some early PCD configs retain the legacy `preica_qc.enabled=true` field and pre-renaming raw channel indices; these files are not byte-identical TCP configs. The documented epoch-union refit procedure supersedes that legacy screen; saved interval provenance and current PreICA/ICA outputs are the effective inputs. This audit does not claim that every historical configuration can be rerun unmodified from raw, or that hashes alone prove every historical execution used the same code version.

## Evidence files

- `audit.json`: cohorts, canonical paths, per-matrix checks/hashes, FC-input/source hashes, freeze verification and downstream config differences.
- `review_and_parameters.json`: component-ID-based Excel/CSV comparisons, review validation evidence, upstream config differences and combined-input checks. The raw comparison includes one v2 pilot config at the PCD102 HC1 run01 copy path; this is not a v1 ICA-config difference.
- `backprojection_spotchecks.json`: initial numerical checks, including the three exceptions.
- `backprojection_exception_checks.json`: resolved review paths and final numerical checks for those exceptions; supersedes their initial failures.

Root and TCP README status summaries were updated to distinguish review completion from FC completion. Temporary audit code was removed after use; no production outputs were deleted.

## Follow-up: Excel exclusion-note check - 2026-12-08

Checked all four local reference workbooks, including worksheet values and cell comments: Subject Level Data Organizing.xlsx (summary, initial file check, EEG_pre_processing_note, Perturbation Summary, Vizard_note), Participant Experience - TCOA 401-416.xlsx, PCD_TCOA_subj_info.xlsx and MFPRL_master_sheet_analysis-TCP-PCD.xlsx. No instruction to skip TCP/TCOA409, 411 or 413 was found. Subject Level Data Organizing concerns the PCD IDs; its documented PCD exclusions do not establish TCP exclusions. The TCOA EEG experience sheet lists 409/411/413 in rows 9/11/13 with notes about practice hours, not EEG exclusion. The master sheet lists the three as TCOA in rows 55/57/59.

Their own current review README entries explicitly state all four backprojections complete and participant FC pending (409 and 411: December 3; 413: December 4). Therefore the available evidence supports an unfinished downstream computation, not an Excel-directed subject exclusion. The precise historical reason the pending jobs were not launched is not established by these files. This finding is limited to locally available reference workbooks; no remote or unprovided workbook was checked. No inclusion policy or processing parameter was changed.
