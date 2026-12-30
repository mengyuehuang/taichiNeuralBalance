# EEG functional connectivity · v3

This analysis follows [v2 source reconstruction and functional connectivity](../auto_fc_pipeline_v2/readme.md). It asks whether network modularity varies by perturbation condition, frequency band or participant group, and how the answer depends on graph construction.

## Reading the analysis

Start with the [results report](report.md) and see the [statistical appendix](report/statistics.md) for all tests. Both summarize an exploratory analysis. Participant-level data are excluded from version control.

## Reproduce the analysis

Order B follows the trial-level metric averaging used for sway energy. Order A retains the FC-first comparison. Both models average within each participant, condition and band.

The [runner](run.py) uses the reviewed 51-person dataset. A clone supplies the code and aggregate report. To rerun it, restore these private inputs under the sibling v2 directory or set `FC_V2` to a restored v2 root.

- `maintenance/final_cohort_audit_20261208_completed/audit.json` with the reviewed runs, matrix paths and SHA-256 hashes
- `output/demographic_group_fc_display/participant_groups.csv` with subject_id and id_series
- The 816 signed FC archives referenced in the audit, preserving their v2 folder structure

Tested with Python 3.14, R 4.4.3 and nlme 3.1-167. Install R with nlme. The runner looks for Rscript on PATH and in standard Windows installations. Set RSCRIPT to its full executable path if needed. Run from the repository root in a Python environment with assertions enabled.

~~~powershell
python -m pip install -r auto_fc_pipeline_v3/requirements.txt
python auto_fc_pipeline_v3/run.py
~~~

The default run replaces the local analysis outputs, report.md, statistical appendix and both SVGs. The written interpretation and checks are specific to the reviewed cohort. Revisit the [templates](shared_code/templates/) before using a different dataset.

| Stage | What it produces |
| --- | --- |
| [01 · Modularity](shared_code/scripts/01_modularity.py) | Input audit, 6,120 graphs, Q per density and 1,632 model rows |
| [02 · Mixed models](shared_code/scripts/02_model.R) | Eight REML fits, marginal F tests, coefficients, residuals and random intercepts |
| [03 · Resampling](shared_code/scripts/03_resampling.py) | Participant-level checks, Holm corrections and cell summaries |
| [04 · Dashboard](shared_code/scripts/04_dashboard.py) | Bilingual Report.html with individual details and a separate aggregate publish/index.html |
| [05 · PDF](shared_code/scripts/05_pdf.py) | EEG_modularity.pdf with a single-participant illustration |
| [06 · Markdown](shared_code/scripts/06_markdown.py) | GitHub report, statistical appendix and cohort SVGs |
| [07 · Worked example](shared_code/scripts/07_example.py) | Interactive example.html and Q.csv with the observed and expected fractions |
| [Optional TCP reproducibility](shared_code/scripts/tcp_reproducibility.py) | Split-half and leave-one-out checks for 14 and 100 nodes, separate from Q modeling |

Use **--analysis-only** for stages 01–03 or **--reports-only** for stages 04–07 after completing the analysis. Add **--tcp** to include the earlier TCP comparison. That step also needs v2's reviewed TCP comparison_metrics.json, old and new archives and demographic group FC files.

The [path helper](shared_code/scripts/paths.py) keeps private results under Git-ignored **output/**. The first sorted subject is the default local example. Set FC_EXAMPLE to a reviewed ID before stage 01 to select another. This changes only the individual illustrations. No step uploads files. Review aggregate results for release before pushing.

For an exact same-machine regression check against the saved spectral analysis snapshot, run the [comparison script](shared_code/scripts/verify_run.py) from the repository root. It checks all nine CSV tables, including paths and numeric values.

~~~powershell
python auto_fc_pipeline_v3/shared_code/scripts/verify_run.py deliverables/Q_study
~~~


## From connectivity to a graph

1. Use the reviewed alpha (8–12 Hz) and beta (13–30 Hz) amplitude-envelope correlation matrices. The 14-ROI route uses symmetric orthogonalization. The 100-parcel route uses pairwise orthogonalization.
2. Match labels across blocks. Exclude the diagonal and Fisher-transform each edge, clipping correlations to ±0.999999 first. Do not double-center.
3. Pair HC1 and HC4 for no perturbation (NP), and HC2 and HC3 for perturbation (P). Compare two orders of averaging at each target density.
   - **A · FC first.** Average the two Fisher z matrices equally, threshold the result, then calculate Q.
   - **B · Q first.** Threshold each block separately, calculate Q, then average the two Q values equally.
4. Keep the highest signed values among unique undirected edges at 5%, 10%, 15%, 20% and 25% density. Round to the nearest integer edge count with ties to even. Convert selected edges to ones, keep all nodes including isolates, and average Q equally over the five densities.
5. Compare seven fixed network labels with a [spectral partition](shared_code/scripts/spectral.py) estimated separately for each graph. Use the leading eigenvector of the modularity matrix B = A − kkᵀ/(2m). For each subgroup subtract the diagonal of its within-block row sums before splitting by eigenvector sign. Keep a split only if it increases full-graph Q. Isolates remain singletons and contribute zero. Repeated top eigenvalues use a deterministic projection onto the leading eigenspace. The split gains must sum to the final Q.

For a graph with *m* edges, Newman’s modularity is the sum over modules of **L/m − (K/2m)²**. L counts edges internal to the module and K sums the degrees of its nodes. With the fixed 14-ROI partition, the only possible internal edges are the seven bilateral pairs. The 100-parcel partition also permits connections between different parcels of the same network within a hemisphere.

## Model and inference

Each person contributes one outcome per condition and band to each of eight models. The R specification uses sum contrasts for all three factors.

```r
options(contrasts = c("contr.sum", "contr.poly"))
fit <- nlme::lme(Q ~ cond * band * group, random = ~1 | id,
                 data = model_data, method = "REML")
anova(fit, type = "marginal")
```

For the sensitivity analysis, form four summaries per person from the condition-by-band cells. These are the grand mean, P minus NP, beta minus alpha, and the difference in condition effects between bands. Flip the signs of the three contrasts across participants to test within-person effects using the absolute equal-group-weighted mean. For group terms, permute labels on the appropriate summary and use the between-group sum of squares. Use 9,999 draws with seed 20261223 and a plus-one correction.

Sign flips assume symmetry under the zero null in each group. Label permutations assume exchangeability, which cohort composition may undermine. Apply Holm adjustment separately to each family of 56 tests (seven effects across eight models). The resampling checks and model F tests use different null assumptions.

## Study reference

- [Sadaghiani et al. (2015), Figure 4 and Graph construction](https://doi.org/10.1073/pnas.1420687112). The paper used 238 fMRI regions and concatenated time segments. These EEG analyses use precomputed block matrices. We use the study’s five costs and distinguish atlas partitions from graph-specific spectral partitions. The EEG atlas, trials and mixed models are study-specific. The article does not specify the original numerical tie handling.
