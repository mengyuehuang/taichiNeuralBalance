"""Check model effects with participant sign flips and label permutations."""

import numpy as np
import pandas as pd
from paths import enter_output
from scipy.stats import f
from statsmodels.stats.multitest import multipletests

enter_output()
d = pd.read_csv("outcomes.csv")
d["model"] = d.nodes.astype(str) + "_" + d.order + "_" + d.partition
r = pd.read_csv("model.csv").query("term!='(Intercept)'").copy()
r["p"] = f.sf(r["F.value"], r.numDF, r.denDF)
rng = np.random.default_rng(20261223)
N = 9999
sign = rng.choice([-1.0, 1.0], (N, 51))
g = d.drop_duplicates("id").sort_values("id").group.to_numpy()
lab = np.array([rng.permutation(g) for i in range(N)])
groups = np.unique(g)
M = np.stack([(lab == t) for t in groups], 1).astype(float)
n = np.array([(g == t).sum() for t in groups])
for model, a in d.groupby("model"):
    t = a.pivot(index="id", columns=["band", "cond"], values="Q").sort_index()
    assert np.array_equal(a.sort_values("id").drop_duplicates("id").group, g)
    x, y, z, w = [t[b, c].values for b in ["alpha", "beta"] for c in ["NP", "P"]]
    for term, h in [
        ("group", (x + y + z + w) / 4),
        ("cond", (y - x + w - z) / 2),
        ("band", (z + w - x - y) / 2),
        ("cond:band", w - z - y + x),
    ]:
        ix = r.model == model
        means = np.array([h[g == u].mean() for u in groups])
        if term != "group":
            weighted = h * np.array([1 / (3 * sum(g == u)) for u in g])
            p = (1 + sum(abs(sign @ weighted) >= abs(weighted.sum()) - 1e-14)) / (N + 1)
            r.loc[ix & (r.term == term), "resample"] = p
            r.loc[ix & (r.term == term), "contrast"] = means.mean()
        observed = np.sum(n * (means - h.mean()) ** 2)
        null = np.sum(n * ((M @ h) / n - h.mean()) ** 2, axis=1)
        r.loc[
            ix & (r.term == (term if term == "group" else term + ":group")), "resample"
        ] = (1 + sum(null >= observed - 1e-14)) / (N + 1)
r["holm56"] = multipletests(r.p, method="holm")[1]
r["resample_holm56"] = multipletests(r["resample"], method="holm")[1]
r.to_csv("tests.csv", index=False)
print(
    r.query("term=='band'")[
        ["model", "contrast", "p", "holm56", "resample", "resample_holm56"]
    ].to_string(index=False)
)
print(r.query("term!='band'").nsmallest(3, "resample")[["model", "term", "resample"]])
print(d.groupby(["model", "band"]).Q.mean().unstack())
d.groupby(["model", "group", "cond", "band"]).Q.agg(["mean", "std", "count"]).to_csv(
    "cells.csv"
)
