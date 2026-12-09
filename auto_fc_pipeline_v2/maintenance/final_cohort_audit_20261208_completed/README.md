# Final cohort recheck - completed 2026-12-08

PCD: 33 participants / 132 HC blocks / 792 matrices. TCP: 18 participants / 72 HC blocks / 432 matrices. Total: 51 participants / 204 HC blocks / 1,224 matrices. No participant, HC, band or route is missing.

TCP409, TCP411 and TCP413 now have completed source reconstruction, both FC routes, waveform/PSD QC and split-half stability checks. All 1,224 matrices passed numerical completeness checks; all 51 runs contain 24 stability-QC rows. The 1,152 previously present matrices are hash-unchanged. Every existing FC input and recorded BP source was rehashed against the preceding audit; the 12 new inputs match their approved sources. The 58 frozen production scripts remain unchanged, allowing only the previously authorized entry adaptation. New configurations match TCP416 except input/output routing and TCP411's existing common-inverse/shared-channel AF7 exclusion.

Earlier review-table housekeeping findings remain documented in the [initial audit](../final_cohort_audit_20261208/README.md): PCD101 HC1/HC2 note-only CSV differences, and resolved review lists for the two early run02 acquisitions. These did not require numerical changes. The earlier three-participant FC gap is now closed.

This recheck does not regenerate cohort-average figures or delivery packages. Existing TCP historical figures/packages must not be relabelled as the new 18-person cohort. Processing methods and numerical parameters were not changed.

See audit.json for the per-participant, per-matrix checks and hashes, and each new run's README and completion_validation.json for rank and stability results.
