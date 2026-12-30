"""Render the local PDF including the individual network example."""

import matplotlib as mpl
import networkx as nx
import numpy as np
import pandas as pd
from paths import enter_output

enter_output()
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from scipy.stats import probplot

ink = "#153249"
sea = "#007a78"
rust = "#bc542c"
slate = "#49647b"
gray = "#dae4e6"
mpl.rcParams.update(
    {
        "font.size": 10,
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": slate,
        "ytick.color": slate,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": gray,
        "axes.titleweight": "bold",
        "pdf.fonttype": 42,
    }
)
d = pd.read_csv("outcomes.csv")
d["model"] = d.nodes.astype(str) + "_" + d.order + "_" + d.partition
g = pd.read_csv("graphs.csv")
tests = pd.read_csv("tests.csv")
di = pd.read_csv("diagnostics.csv")
keys = [f"{k}_{o}_{p}" for k in (14, 100) for p in ["fixed", "optimized"] for o in "AB"]


def label(k):
    return k.replace("_", "  ").replace("optimized", "Louvain")


pdf = PdfPages("EEG_modularity.pdf")


def page(title, subtitle):
    global fig
    fig = plt.figure(figsize=(12, 8))
    txt(
        0.055,
        0.943,
        "TAI CHI   /   EEG     +     EXPLORATORY ANALYSIS                                       51 PEOPLE     •     2 CONDITIONS     •     2 BANDS",
        10,
        sea,
        True,
    )
    txt(0.055, 0.865, title, 22, ink, True)
    txt(0.055, 0.82, subtitle, 11, slate)


def txt(x, y, s, size=11, color=ink, b=False):
    fig.text(x, y, s, fontsize=size, color=color, weight="bold" if b else "normal")


def save(i):
    txt(
        0.055,
        0.031,
        "NEURAL BALANCE      /      Exploratory results     •     Young 21     Older 18     Tai Chi 12",
        9,
        slate,
    )
    txt(0.9, 0.031, f"{i:02d}  /  07", 9, sea, True)
    pdf.savefig(fig)
    if i in [1, 2, 3]:
        fig.savefig(f"figure{i}.png", dpi=135)
    plt.close(fig)


def table(rect, cols, rows, fs=10):
    ax = fig.add_axes(rect)
    ax.axis("off")
    t = ax.table(
        cellText=rows,
        colLabels=cols,
        cellLoc="center",
        bbox=[0, 0, 1, 1],
        colWidths=[0.19] + [0.81 / (len(cols) - 1)] * (len(cols) - 1),
    )
    t.auto_set_font_size(False)
    t.set_fontsize(fs)
    for (i, j), c in t.get_celld().items():
        c.set_edgecolor("white")
        c.set_facecolor(ink if not i else "#e4f2f1" if i % 2 else "#f2f6f7")
        c.get_text().set_color("white" if not i else ink)


def pv(x):
    return "<.0001" if x < 0.0001 else f"{x:.4f}"


page(
    "The band contrast depends on the analysis route",
    "Mean Newman’s Q across five densities. Positive contrasts indicate higher Q for beta than alpha.",
)
r = tests.query("term=='band'").set_index("model").loc[keys]
ax = fig.add_axes([0.23, 0.45, 0.68, 0.28])
ax.barh(range(8), r.contrast, color=[sea] * 4 + [rust] * 4, height=0.62)
ax.set_yticks(range(8), [label(k) for k in keys])
ax.invert_yaxis()
ax.set_xlim(0, 0.063)
for j, v in enumerate(r.contrast):
    ax.text(v + 0.0008, j, f"+{v:.4f}", va="center")
txt(
    0.055,
    0.765,
    "Beta minus alpha   /   equal weight for each group and condition",
    12,
    ink,
    True,
)
txt(0.055, 0.346, "14 ROIs", 14, sea, True)
txt(
    0.055,
    0.304,
    "Fixed modules gave nominal band p = .0335 (A) and .0340 (B). Neither survived correction. No 14-ROI term survived.",
    10.8,
)
txt(0.055, 0.245, "100 parcels", 14, rust, True)
txt(
    0.055,
    0.205,
    "All four band tests survived Holm correction (adjusted p ≤ .00013). No group, condition or interaction term survived.",
    10.8,
)
txt(
    0.055,
    0.137,
    "A   Average Fisher z matrices before computing Q.       B   Compute Q in each trial before averaging.",
    11,
    ink,
    True,
)
txt(
    0.055,
    0.094,
    "The routes differ in both spatial resolution and leakage correction. The contrast cannot isolate either choice.",
    10,
    slate,
)
save(1)
page(
    "What survives the density threshold?",
    "One illustrative participant, alpha band, 14 ROIs, order A. Each panel retains 14 of 91 possible edges (target 15%).",
)

case = np.load("case.npz")
z = case["14alpha"]
names = case["14names"]
colors = ["#147d80", "#b65030", "#5466af", "#99722b", "#88357d", "#49893c", "#344963"]
for j, (a, b) in enumerate([(0, 3), (1, 2)]):
    ax = fig.add_axes([0.05 + 0.46 * j, 0.3, 0.425, 0.43])
    ax.axis("off")
    w = (z[a] + z[b]) / 2
    u = np.triu_indices(14, 1)
    ii = np.argsort(-w[u])[:14]
    G = nx.Graph()
    G.add_nodes_from(range(14))
    G.add_edges_from(zip(u[0][ii], u[1][ii]))
    iso = list(nx.isolates(G))
    H = G.subgraph(set(G) - set(iso))
    pos = nx.spring_layout(H, seed=28, iterations=400, method="force")
    q = nx.community.modularity(G, [{i, i + 7} for i in range(7)])
    txt(
        0.06 + 0.46 * j,
        0.752,
        ["No perturbation", "Perturbation"][j] + f"     /     Q = {q:.4f}",
        13,
        sea,
        True,
    )
    nx.draw_networkx_edges(
        H,
        pos,
        ax=ax,
        edge_color=[rust if i % 7 == k % 7 else "#95acbb" for i, k in H.edges],
        width=2,
    )
    nx.draw_networkx_nodes(
        H, pos, node_color=[colors[i % 7] for i in H], node_size=490, ax=ax
    )
    nx.draw_networkx_labels(
        H,
        pos,
        labels={i: ("L" if i < 7 else "R") + str(i % 7 + 1) for i in H},
        font_size=9,
        font_color="white",
        ax=ax,
    )
    ax.margins(0.14)
    txt(0.058 + 0.46 * j, 0.256, "Isolated   " + ", ".join(names[iso]), 9)
for j, n in enumerate(names[:7]):
    txt(0.055 + j * 0.129, 0.19, str(j + 1) + " " + n[3:], 10, colors[j], True)
txt(
    0.055,
    0.13,
    "Color marks the fixed network. Rust edges join bilateral partners. L and R denote hemispheres. Isolates remain in Q.",
    10,
)
txt(
    0.055,
    0.09,
    "Spring layouts are fitted separately. Positions have no anatomical meaning. This example does not estimate a group effect.",
    10,
    slate,
)
save(2)
page(
    "Sparse graphs limit the fixed 14-ROI analysis",
    "Only seven of 91 pairs can be within-network edges under the bilateral partition.",
)
for j, k in enumerate([14, 100]):
    ax = fig.add_axes([0.09 + 0.46 * j, 0.48, 0.36, 0.24])
    for o, c in zip("AB", [sea, rust]):
        a = g[(g.nodes == k) & (g.order == o)].groupby("cost").isolates.mean()
        ax.plot(a.index, a, "o-", label="Order " + o, color=c)
    ax.set_title(str(k) + " nodes")
    ax.set_ylabel("Mean isolated nodes")
    ax.set_xticks(a.index)
    ax.set_xlabel("Target density (%)")
    ax.legend(frameon=False)
v = d.pivot(
    index=["nodes", "partition", "id", "cond", "band"], columns="order", values="Q"
)
rows = []
for (k, p), x in v.groupby(["nodes", "partition"]):
    rows.append(
        [
            str(k) + " " + p.replace("optimized", "Louvain"),
            f"{x.A.mean():.4f}",
            f"{x.B.mean():.4f}",
            f"{(x.A - x.B).abs().mean():.4f}",
            f"{x.A.corr(x.B):.3f}",
            f"{(x.A < 0).mean():.1%}",
            f"{(x.B < 0).mean():.1%}",
        ]
    )
table(
    [0.055, 0.158, 0.89, 0.21],
    [
        "Partition",
        "Mean A",
        "Mean B",
        "Mean |A−B|",
        "A vs B r",
        "Q < 0 (A)",
        "Q < 0 (B)",
    ],
    rows,
)
txt(
    0.055,
    0.096,
    "Table pools 204 person × condition × band cells per route. Correlations are descriptive. Optimizing the partition favors larger Q.",
    9.8,
    slate,
)
save(3)
page(
    "Participant distributions across all eight models",
    "Each dot averages two conditions within one person and band. Boxes show medians and interquartile ranges.",
)
for i, k in enumerate(keys):
    ax = fig.add_axes([0.075 + (i % 4) * 0.23, 0.511 - (i // 4) * 0.35, 0.19, 0.205])
    a = d[d.model == k].groupby(["id", "band"]).Q.mean().unstack()
    for j, c in enumerate([sea, rust]):
        x = a.iloc[:, j]
        ax.boxplot(
            x,
            positions=[j],
            widths=0.55,
            showfliers=False,
            medianprops={"color": ink, "linewidth": 2},
        )
        ax.scatter(
            j + np.random.default_rng(i).uniform(-0.19, 0.19, len(x)),
            x,
            s=10,
            color=c,
            alpha=0.55,
        )
    ax.set_title(label(k), fontsize=11)
    ax.set_xticks([0, 1], ["Alpha", "Beta"])
    ax.set_xlim(-0.55, 1.55)
txt(
    0.055,
    0.087,
    "Vertical scales differ across panels. Each box contains 51 people. The model on page 5 also accounts for group and condition.",
    10,
    slate,
)
save(4)
terms = [
    "cond",
    "band",
    "group",
    "cond:band",
    "cond:group",
    "band:group",
    "cond:band:group",
]
page(
    "Which effects were supported?",
    "C = condition, B = band, G = group. Each model includes all interactions and a random intercept for participant.",
)
for j, col in enumerate(["p", "resample"]):
    txt(
        0.055,
        0.755 - j * 0.32,
        [
            "Mixed model   /   marginal F tests, unadjusted p",
            "Participant resampling   /   sensitivity tests, unadjusted p",
        ][j],
        12,
        sea,
        True,
    )
    table(
        [0.055, 0.48 - j * 0.32, 0.89, 0.255],
        ["Model", "C", "B", "G", "C × B", "C × G", "B × G", "C × B × G"],
        [
            [label(k)]
            + [pv(a) for a in tests[tests.model == k].set_index("term").loc[terms, col]]
            for k in keys
        ],
        9,
    )
txt(
    0.055,
    0.105,
    "Holm correction across 56 tests per table retained only the four 100-parcel band effects in both tables.",
    10,
    ink,
    True,
)
txt(
    0.055,
    0.073,
    "Resampling uses a different null model. Its p values are a sensitivity check rather than an exact replication of the F tests.",
    9.5,
    slate,
)
save(5)
page(
    "Residual checks and analysis choices",
    "Conditional residual Q–Q plots. Departures from the reference line flag distributional differences, particularly in the tails.",
)
for i, k in enumerate(keys):
    ax = fig.add_axes([0.071 + (i % 4) * 0.23, 0.6 - (i // 4) * 0.213, 0.18, 0.135])
    r = di[di.model == k].resid
    (x, y), (a, b, _) = probplot(r)
    ax.scatter(x, y, s=4, color=sea)
    ax.plot(x, a * x + b, color=rust)
    ax.set_title(label(k), fontsize=10)
    ax.tick_params(labelsize=8)
for i, line in enumerate(
    [
        "14-ROI fits show tail deviations. In 14 B fixed, the subject intercept SD is near zero (≈0.000002 vs residual SD 0.0419).",
        "Inputs: reviewed FC, symmetric correction for 14 and pairwise for 100. No double-centering. NP uses HC1/4, P uses HC2/3.",
        "Binary graphs retain the highest signed Fisher z values at 5, 10, 15, 20 and 25% (nearest edge count, ties to even).",
        "All retained edges were positive. Q uses seven fixed networks or best of five Louvain starts per graph (γ = 1).",
        "Models: REML, R nlme, sum contrasts. Each person contributes four outcomes per model. No trial is treated as a new person.",
        "9,999 draws: sign flips of subject contrasts for C, B and C × B assume sign symmetry under zero in each group.",
        "Group terms permute group labels on subject means or contrasts, assuming exchangeability. Fixed order and cohort imbalance",
        "limit inference. These exploratory analyses do not establish effects of training or address sway energy.",
    ]
):
    txt(0.055, 0.30 - 0.032 * i, line, 9.6, ink if i == 0 else slate, i == 0)
save(6)
page(
    "Group means under both conditions",
    "Trial-level Q averaged within condition (B), fixed networks. Whiskers span one standard error of the participant mean.",
)
for i, k in enumerate([14, 100]):
    for j, b in enumerate(["alpha", "beta"]):
        ax = fig.add_axes([0.103 + 0.455 * j, 0.508 - 0.334 * i, 0.343, 0.217])
        a = d[(d.model == str(k) + "_B_fixed") & (d.band == b)]
        for h, (cond, color) in enumerate([("NP", sea), ("P", rust)]):
            t = (
                a[a.cond == cond]
                .groupby("group")
                .Q.agg(["mean", "sem"])
                .loc[["Young", "Older", "TaiChi"]]
            )
            ax.errorbar(
                np.arange(3) + (-0.07 if h == 0 else 0.07),
                t["mean"],
                yerr=t["sem"],
                fmt="o",
                color=color,
                capsize=5,
                label=cond,
            )
        ax.set_xticks(range(3), ["Young", "Older", "Tai Chi"])
        ax.set_xlim(-0.4, 2.4)
        ax.set_title(str(k) + " nodes   /   " + b)
        ax.set_ylabel("Mean Q")
        ax.set_ylim((-0.16, -0.045) if i == 0 else (-0.035, 0.06))
        if not i and not j:
            ax.legend(loc="upper left", ncol=2, frameon=False, fontsize=9)
txt(
    0.055,
    0.088,
    "Teal = no perturbation (NP). Rust = perturbation (P). Error bars describe cell means, not paired differences.",
    10,
    slate,
)
save(7)
pdf.close()
