"""Walk through fixed-network modularity for one local example."""

import csv
import json

import networkx as nx
import numpy as np
import pandas as pd
from paths import OUTPUT, TEMPLATES, enter_output

enter_output()
out = OUTPUT


example = (out / "example.txt").read_text(encoding="utf8")
inputs = pd.read_csv(out / "inputs.csv").query("id==@example and nodes==14")
allgraphs = {}
rows = []
for band in ["alpha", "beta"]:
    z = []
    for h in range(1, 5):
        data = np.load(inputs.query("HC==@h and band==@band").file.item())
        names = data["roi_names"].tolist()
        if h == 1:
            labels = names
        assert names == labels and all(
            names[i][3:] == names[i + 7][3:] for i in range(7)
        )
        a = data["fc14_signed"].copy()
        np.fill_diagonal(a, 0)
        assert np.allclose(a, a.T) and np.max(abs(a)) < 1
        z.append(np.arctanh(a))
    for cond, x in [("NP", (z[0] + z[3]) / 2), ("P", (z[1] + z[2]) / 2)]:
        edges = sorted(
            [(float(x[i, j]), int(i), int(j)) for i, j in zip(*np.triu_indices(14, 1))],
            reverse=True,
        )
        for cost in [5, 10, 15, 20, 25]:
            m = round(91 * cost / 100)
            assert edges[m - 1][0] > edges[m][0] and edges[m - 1][0] > 0
            G = nx.Graph()
            G.add_nodes_from(range(14))
            G.add_edges_from([(i, j) for _, i, j in edges[:m]])
            parts = [{i, i + 7} for i in range(7)]
            k = [sum(G.degree(v) for v in g) for g in parts]
            l = [G.subgraph(g).number_of_edges() for g in parts]
            q = nx.community.modularity(G, parts)
            expected = sum(i * i for i in k) / (4 * m * m)
            assert abs(q - (sum(l) / m - expected)) < 1e-10
            pos = nx.spring_layout(G, seed=23, iterations=300, method="force", scale=1)
            allgraphs[band + cond + str(cost)] = {
                "pos": [pos[i].tolist() for i in range(14)],
                "edges": edges[:m],
                "l": l,
                "k": k,
                "q": q,
                "exp": expected,
            }
            rows.append(
                [
                    band,
                    cond,
                    cost,
                    m,
                    m / 91,
                    sum(l),
                    expected,
                    q,
                    len(list(nx.isolates(G))),
                ]
            )
            if band == "alpha":
                print(cond, cost, k, l, round(q, 5), len(list(nx.isolates(G))))
            if band == "alpha" and cost == 15:
                print([(round(v, 4), names[i], names[j]) for v, i, j in edges[:m]])
with (out / "Q.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "band",
            "condition",
            "cost_percent",
            "m",
            "actual_density",
            "within",
            "expected_fraction",
            "Q",
            "isolates",
        ]
    )
    w.writerows(rows)
for i in range(0, 20, 5):
    print(rows[i][:2], np.mean([r[-2] for r in rows[i : i + 5]]))
if (TEMPLATES / "view.template").exists():
    (out / "example.html").write_text(
        (TEMPLATES / "view.template")
        .read_text(encoding="utf8")
        .replace("/*DATA*/", json.dumps([labels, allgraphs])),
        encoding="utf8",
    )
