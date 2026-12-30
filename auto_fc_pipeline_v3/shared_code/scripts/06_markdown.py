"""Regenerate the cohort report and figures for the reviewed study."""

import json
from pathlib import Path

import matplotlib as mpl
import networkx as nx
import numpy as np
import pandas as pd
from paths import ROOT, TEMPLATES, enter_output

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

enter_output()
out = ROOT
(out / "report/figures").mkdir(parents=True, exist_ok=True)
t = pd.read_csv("tests.csv")
d = json.loads(
    Path("publish/index.html")
    .read_text(encoding="utf8")
    .split("const D=")[1]
    .split(",local=")[0]
)
keys = [f"{n}_{a}_{p}" for n in [14, 100] for p in ["fixed", "spectral"] for a in "AB"]


def label(k):
    return k.replace("_", " ").replace("spectral", "Spectral")


def table(cols, rows):
    def line(x):
        return "| " + " | ".join(map(str, x)) + " |"

    return "\n".join(
        [
            line(cols),
            line(["---"] + ["---:"] * (len(cols) - 1)),
            *[line(x) for x in rows],
        ]
    )


def pv(x):
    return f"{x:.3g}" if x < 0.0001 else f"{x:.4f}"


b = t[t.term == "band"].set_index("model").loc[keys]
assert len(t) == 56 and set(t.model) == set(keys)
# Guard the cohort-specific written findings against stale input or changed results.
for column in ("holm56", "resample_holm56"):
    hits = t[t[column] < 0.05]
    assert set(zip(hits.model, hits.term)) == {(k, "band") for k in keys if k.startswith("100_")}
assert (t.loc[t.term == "band", "contrast"] > 0).all()
bands = table(
    ["Model", "β − α", "Model p", "Holm p", "Resampling Holm p"],
    [
        [label(k), f"{r.contrast:+.4f}", pv(r.p), pv(r.holm56), pv(r.resample_holm56)]
        for k, r in b.iterrows()
    ],
)
g = pd.read_csv("graphs.csv").groupby(["cost", "nodes"])[["m", "isolates"]].mean()
density = table(
    ["Target", "14 edges", "14 isolates", "100 edges", "100 isolates"],
    [
        [
            str(c) + "%",
            *[
                v
                for n in [14, 100]
                for v in [int(g.loc[(c, n), "m"]), f"{g.loc[(c, n), 'isolates']:.2f}"]
            ],
        ]
        for c in [5, 10, 15, 20, 25]
    ],
)
agreement = table(
    [
        "Nodes and partition",
        "A vs B r",
        "Mean absolute difference",
        "Q < 0 in A",
        "Q < 0 in B",
    ],
    [
        [
            str(a["nodes"]) + " " + label(a["partition"]),
            f"{a['r']:.3f}",
            f"{a['mad']:.4f}",
            f"{a['na']:.1%}",
            f"{a['nb']:.1%}",
        ]
        for a in d["compare"]
    ],
)
(out / "report.md").write_text(
    (TEMPLATES / "report.template")
    .read_text(encoding="utf8")
    .replace("{{bands}}", bands)
    .replace("{{density}}", density)
    .replace("{{agreement}}", agreement),
    encoding="utf8",
)
parts = [
    "# Statistical appendix",
    "[Report](../report.md) · [Methods](../README.md)",
    "C = condition, B = band, G = group.",
    "Each table covers the same 7 terms in 8 models.",
    "A averages FC first. B averages Q first.",
    "Models use 204 observations from 51 participants.",
    "**Bold p-values** are below 0.05. The last row counts models meeting this threshold for each effect. "
    "Holm tables use adjusted p-values. The eight models use the same participants.",
]
terms = ["cond", "band", "group", "cond:band", "cond:group", "band:group", "cond:band:group"]
for col, title in [
    ("p", "Marginal F tests"),
    ("holm56", "Marginal F tests after Holm correction"),
    ("resample", "Participant resampling"),
    ("resample_holm56", "Participant resampling after Holm correction"),
]:
    values = t.pivot(index="model", columns="term", values=col).loc[keys, terms]
    assert values.notna().all().all()
    rows = [
        [label(k)] + [f"**{pv(x)}**" if x < 0.05 else pv(x) for x in row]
        for k, row in values.iterrows()
    ]
    counts = (values < 0.05).sum()
    rows.append(
        ["**Significant?**"]
        + [f"**Yes ({n}/{len(keys)})**" if n else "No" for n in counts]
    )
    parts += [
        "## " + title,
        table(["Model", "C", "B", "G", "C × B", "C × G", "B × G", "C × B × G"], rows),
    ]
parts += [
    "## Conditional residuals",
    "Residual Normality p values are descriptive because residuals can be dependent. Small p values flag departures from normality. Larger values cannot establish normality.",
    table(
        ["Model", "Intercept SD", "Residual SD", "Residual Normality p"],
        [
            [label(k), f"{r.rsd:.6f}", f"{r.sigma:.5f}", pv(r.SW)]
            for k, r in b.iterrows()
        ],
    ),
    "## Group means for fixed networks, order B",
    "Values are mean Q ± one standard error. NP denotes no perturbation and P denotes perturbation.",
]
a = pd.read_csv("cells.csv")
parts.append(
    table(
        ["Nodes", "Band", "Group", "n", "NP", "P"],
        [
            [
                k,
                h,
                u,
                r["count"].iloc[0],
                *[
                    f"{x['mean']:.4f} ± {x['std'] / np.sqrt(x['count']):.4f}"
                    for _, x in r.sort_values("cond").iterrows()
                ],
            ]
            for k in [14, 100]
            for h in ["alpha", "beta"]
            for u in ["Young", "Older", "TaiChi"]
            for r in [a[(a.model == f"{k}_B_fixed") & (a.band == h) & (a.group == u)]]
        ],
    )
)
(out / "report/statistics.md").write_text("\n\n".join(parts) + "\n", encoding="utf8")
mpl.rcParams.update(
    {
        "svg.hashsalt": "v3",
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.edgecolor": "#bacad1",
        "text.color": "#18374b",
    }
)
colors = ["#147d80", "#b65030", "#5466af", "#99722b", "#88357d", "#49893c", "#344963"]


def save(n):
    plt.savefig(out / f"report/figures/{n}.svg", metadata={"Date": None})
    plt.savefig(n + "_check.png", dpi=65)
    plt.close()


fig, axs = plt.subplots(1, 2, figsize=(12, 5.4))
fig.subplots_adjust(bottom=0.23, top=0.85, wspace=0.06)
for ax, c in zip(axs, ["NP", "P"]):
    r = d["graphs"]["meanalpha" + c + "15"]
    G = nx.Graph()
    G.add_edges_from((i, j) for i, j, w in r["e"])
    pos = nx.spring_layout(
        nx.Graph(
            sorted(
                {
                    (i, j)
                    for code in ["NP", "P"]
                    for i, j, w in d["graphs"]["meanalpha" + code + "15"]["e"]
                }
            )
        ),
        seed=19,
        iterations=350,
        method="force",
    )
    ax.set_title(
        ("No perturbation" if c == "NP" else "Perturbation") + f"     Q = {r['q']:.4f}"
    )
    nx.draw_networkx(
        G,
        pos,
        labels={i: ("L" if i < 7 else "R") + str(i % 7 + 1) for i in G},
        node_color=[colors[i % 7] for i in G],
        node_size=615,
        font_size=10,
        font_color="white",
        edge_color=["#d05928" if i % 7 == j % 7 else "#94aeb8" for i, j in G.edges],
        width=2,
        ax=ax,
    )
    ax.axis("off")
    ax.margins(0.14)
    ax.text(
        0.5,
        -0.13,
        "Isolated: " + ", ".join(d["names"][i] for i in range(14) if i not in G),
        ha="center",
        transform=ax.transAxes,
        fontsize=10,
    )
fig.legend(
    handles=[
        Line2D(
            [],
            [],
            marker="o",
            color=c,
            linestyle="",
            label=str(i + 1) + " " + d["names"][i][3:],
        )
        for i, c in enumerate(colors)
    ],
    loc="lower center",
    ncol=7,
    frameon=False,
    columnspacing=0.9,
    handletextpad=0.25,
)
save("networks")
fig, axs = plt.subplots(2, 2, figsize=(11, 6.7), sharey="row", layout="constrained")
for i, k in enumerate([14, 100]):
    for j, h in enumerate(["alpha", "beta"]):
        ax = axs[i, j]
        for u, (c, col) in enumerate([("NP", "#007a78"), ("P", "#bc542c")]):
            x = (
                a[(a.model == f"{k}_B_fixed") & (a.band == h) & (a.cond == c)]
                .set_index("group")
                .loc[["Young", "Older", "TaiChi"]]
            )
            ax.errorbar(
                np.arange(3) + 0.15 * u - 0.075,
                x["mean"],
                yerr=x["std"] / np.sqrt(x["count"]),
                fmt="o",
                capsize=5,
                color=col,
                label=c,
            )
        ax.set_xticks(range(3), ["Young", "Older", "Tai Chi"])
        ax.set_title(f"{k} nodes  /  {h}")
        ax.set_xlim(-0.45, 2.45)
        ax.set_ylabel("Mean Q")
        ax.margins(y=0.3)
        ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9)
save("groups")
