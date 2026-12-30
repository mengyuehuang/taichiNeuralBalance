# Modularity across frequency bands and perturbation conditions

**Exploratory EEG analysis** · 51 participants · 21 younger adults, 18 older adults and 12 Tai Chi practitioners

**Beta exceeded alpha in all eight models.** After Holm correction, the band contrast remained significant in the four 100-parcel models only. No condition, group or interaction term survived correction. This does not establish that the groups respond equivalently.

[Methods](README.md) · [All tests and diagnostics](report/statistics.md)

## 1. Band contrast

The contrast is beta minus alpha in Newman’s Q, with equal weight for each group and condition. **A** averages Fisher z matrices before computing Q. **B** computes Q per block and then averages Q. Both use five densities. Fixed uses seven atlas networks. Spectral uses a separate leading-eigenvector partition for each graph. The two resolutions also use different leakage corrections, so this comparison cannot isolate the effect of resolution.

| Model | β − α | Model p | Holm p | Resampling Holm p |
| --- | ---: | ---: | ---: | ---: |
| 14 A fixed | +0.0159 | 0.0335 | 1.0000 | 1.0000 |
| 14 B fixed | +0.0129 | 0.0340 | 1.0000 | 1.0000 |
| 14 A Spectral | +0.0218 | 0.1024 | 1.0000 | 1.0000 |
| 14 B Spectral | +0.0121 | 0.2703 | 1.0000 | 1.0000 |
| 100 A fixed | +0.0215 | 1.3e-08 | 7.13e-07 | 0.0056 |
| 100 B fixed | +0.0163 | 1.34e-09 | 7.48e-08 | 0.0056 |
| 100 A Spectral | +0.0494 | 3.75e-07 | 2.03e-05 | 0.0056 |
| 100 B Spectral | +0.0351 | 2.15e-06 | 0.0001 | 0.0106 |

For fixed 14-ROI modules, the nominal band tests gave p = .0335 and .0340. The corresponding participant-level sign-flip checks gave .0358 and .0587. None survived correction. All four 100-parcel band effects survived both families of tests. The eight models reuse the same participants.

## 2. Network structure

![Two spring layouts of the cohort-average alpha graph](report/figures/networks.svg)

The illustration uses all 51 participants, alpha, 14 ROIs and 14 retained edges (target density 15%). Each person contributes equally after averaging the two blocks per condition. **Q of the cohort-average graph differs from the average of participant Q values** used in the models. Colors mark fixed networks. Nodes sharing a color represent left and right hemispheres. Rust edges join same-network pairs. Isolates are listed separately and count in the graph. Both panels use one spring layout fitted to the union of edges. Distances do not represent anatomy.

**What changes?** The two graphs share 12 of 14 edges and have the same fixed Q to four decimal places. Two edges per graph are unique to that condition. Q summarizes within-network connectivity relative to a degree-based baseline, so different edge patterns can yield the same score.

## 3. Graph density and averaging order

| Target | 14 edges | 14 isolates | 100 edges | 100 isolates |
| --- | ---: | ---: | ---: | ---: |
| 5% | 5 | 7.99 | 248 | 41.13 |
| 10% | 9 | 5.69 | 495 | 25.76 |
| 15% | 14 | 3.91 | 742 | 17.39 |
| 20% | 18 | 2.84 | 990 | 12.26 |
| 25% | 23 | 1.92 | 1238 | 8.78 |

At 5% density, a 14-node graph retains just five edges and leaves about eight nodes isolated on average. Means here pool condition and block graphs, counting each graph once. A negative fixed Q means fewer internal edges than expected under the degree-based baseline. It does not indicate negative EEG correlations.

| Nodes and partition | A vs B r | Mean absolute difference | Q < 0 in A | Q < 0 in B |
| --- | ---: | ---: | ---: | ---: |
| 14 fixed | 0.777 | 0.0268 | 96.1% | 99.5% |
| 14 Spectral | 0.820 | 0.0493 | 0.0% | 0.0% |
| 100 fixed | 0.954 | 0.0091 | 40.7% | 42.2% |
| 100 Spectral | 0.929 | 0.0229 | 0.0% | 0.0% |

Agreement uses 204 paired participant × condition × band outcomes per row. High correlation can coexist with differences in magnitude. Spectral partitioning uses the observed graph to increase Q. A larger score alone does not establish biological validity.

## 4. Differences by group and condition

![Mean modularity by condition, band, group and resolution](report/figures/groups.svg)

Fixed networks, order B. Error bars show one standard error of each group mean. They do not quantify the paired change. See the [group means and all interaction tests](report/statistics.md).

## 5. Interpretation and decisions

- **Module definition.** The fixed 14-ROI analysis counts only seven possible internal edges. Decide whether bilateral coupling or a broader community structure is the target.
- **Density.** Sparse graphs leave many nodes disconnected. Choose a density range on methodological grounds before drawing substantive conclusions.
- **Averaging.** Use A to describe a condition-average network, or B to describe average trial modularity. Keep the estimand explicit.
- **Model checks.** The 14-ROI fits show residual tail deviations. The fixed B random-intercept SD is near zero. Treat nominal p values cautiously.

The condition order was fixed. Study source and group membership overlap unevenly. These data support descriptive associations and do not establish training effects. No sway-energy outcomes entered these models.
