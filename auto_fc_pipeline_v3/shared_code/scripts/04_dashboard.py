"""Build the aggregate dashboard first, then add local participant details."""

import hashlib
import json
import re
import zipfile
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from paths import TEMPLATES, enter_output
from scipy.stats import probplot

enter_output()


def read(x):
    return pd.read_csv(x + ".csv")


D = {}
t = read("tests")
assert len(t) == 56 and set(t.model.str.split("_").str[-1]) == {"fixed", "spectral"}
D["tests"] = json.loads(t.to_json(orient="records", double_precision=15))
D["cells"] = read("cells").to_dict("records")
o = read("outcomes")
g = read("graphs")
D["density"] = (
    g.groupby(["nodes", "order", "cost"], as_index=False)[
        ["m", "isolates", "inside", "fixed", "spectral"]
    ]
    .mean()
    .to_dict("records")
)
D["compare"] = []
for (n, p), a in o.groupby(["nodes", "partition"]):
    y = a.pivot(index=["id", "cond", "band"], columns="order", values="Q")
    D["compare"].append(
        {
            "nodes": int(n),
            "partition": p,
            "r": y.A.corr(y.B),
            "mad": (y.A - y.B).abs().mean(),
            "na": (y.A < 0).mean(),
            "nb": (y.B < 0).mean(),
        }
    )
D["boxes"] = {}
D["qq"] = {}
detail = {}
for key, d in read("diagnostics").groupby("model"):
    n, a, p = key.split("_")
    rows = o[(o.nodes == int(n)) & (o.order == a) & (o.partition == p)]
    v = rows.groupby(["id", "band"]).Q.mean().unstack().values
    assert v.shape == (51, 2)
    D["boxes"][key] = np.quantile(v, [0.05, 0.25, 0.5, 0.75, 0.95], axis=0).T.tolist()
    (x, y), (k, b, _) = probplot(d.resid)
    D["qq"][key] = np.quantile([x, y], np.linspace(0.025, 0.975, 39), axis=1).T.tolist()
    detail[key] = {"v": v.tolist(), "qq": np.stack([x, y], 1).tolist()}
example = Path("example.txt").read_text(encoding="utf8")
case = np.load("case.npz")
D["names"] = case["14names"].tolist()
D["graphs"] = {}


def graphs(name, arr):
    for band, Z in arr.items():
        for c, z in [("NP", (Z[0] + Z[3]) / 2), ("P", (Z[1] + Z[2]) / 2)]:
            i, j = np.triu_indices(14, 1)
            for cost in [5, 10, 15, 20, 25]:
                idx = np.argsort(-z[i, j], kind="stable")[: round(91 * cost / 100)]
                edges = [(int(i[h]), int(j[h]), z[i[h], j[h]]) for h in idx]
                G = nx.Graph()
                G.add_nodes_from(range(14))
                G.add_edges_from([(a, b) for a, b, w in edges])
                parts = [{u, u + 7} for u in range(7)]
                Q = nx.community.modularity(G, parts)
                if name == "case":
                    row = g.query(
                        "id==@example and nodes==14 and order=='A' and cond==@c and band==@band and cost==@cost"
                    )
                    assert abs(row.fixed.item() - Q) < 1e-10
                H = G.subgraph(set(G) - set(nx.isolates(G)))
                pos = nx.spring_layout(H, seed=28, iterations=400, method="force")
                D["graphs"][name + band + c + str(cost)] = {
                    "q": Q,
                    "e": edges,
                    "pos": [pos[u].tolist() if u in pos else None for u in G],
                }


arr = {}
for band, r in read("inputs").query("nodes==14").groupby("band"):
    a = []
    for h, rr in r.groupby("HC"):
        assert len(rr) == rr.id.nunique() == 51
        stack = []
        for rec in rr.itertuples():
            assert hashlib.sha256(Path(rec.file).read_bytes()).hexdigest() == rec.sha256
            with np.load(rec.file) as d:
                assert d["roi_names"].tolist() == D["names"]
                x = d["fc14_signed"].copy()
                np.fill_diagonal(x, 0)
                stack.append(np.arctanh(x))
        a.append(np.mean(stack, axis=0))
    arr[band] = a
graphs("mean", arr)


def build(path):
    s = (
        (TEMPLATES / "dashboard.template")
        .read_text(encoding="utf8")
        .replace("/*DATA*/", json.dumps(D, allow_nan=False, separators=(",", ":")))
    )
    assert not re.search(r"(?:PCD|TCP)\d{3}|Users\\|@illinois", s)
    path.write_text(s, encoding="utf8")


folder = Path("publish")
folder.mkdir(exist_ok=True)
build(folder / "index.html")
with zipfile.ZipFile("publish.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.write(folder / "index.html", "index.html")
D["detail"] = detail
graphs("case", {b: case["14" + b] for b in ["alpha", "beta"]})
build(Path("Report.html"))
