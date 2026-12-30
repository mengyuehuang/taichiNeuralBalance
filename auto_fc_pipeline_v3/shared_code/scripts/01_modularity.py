"""Verify v2 inputs, compute both graph orders and average Q across densities."""

import csv
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from paths import V2, enter_output, matrix_path

enter_output()
v = V2


def process(arg):
    sid, group, files, example = arg
    rows = []
    mats = {}
    used = []
    for k in (14, 100):
        labels = None
        for band in ["alpha", "beta"]:
            Z = []
            for h in range(1, 5):
                (rec,) = [
                    a
                    for a in files
                    if f"_HC{h}_" in a["file"]
                    and a["file"].endswith(
                        f"_{band}_fc" + ("14" if k == 14 else "") + ".npz"
                    )
                ]
                p = matrix_path(rec["file"])
                assert hashlib.sha256(p.read_bytes()).hexdigest() == rec["sha256"]
                used.append([sid, k, band, h, str(p), rec["sha256"]])
                with np.load(p) as d:
                    x = d[f"fc{k}_signed"].astype(float)
                    names = list(
                        d["roi_names" if k == 14 else "parcel_names"].astype(str)
                    )
                if labels is None:
                    labels = names
                assert len(set(names)) == k and set(names) == set(labels)
                idx = [names.index(l) for l in labels]
                x = x[np.ix_(idx, idx)]
                assert (
                    x.shape == (k, k)
                    and np.isfinite(x).all()
                    and np.allclose(x, x.T)
                    and abs(x).max() < 1.000001
                )
                np.fill_diagonal(x, 0)
                Z.append(np.arctanh(x.clip(-0.999999, 0.999999)))
            labs = [s.split("_")[1 if k == 14 else 2] for s in labels]
            modules = [
                {i for i, l in enumerate(labs) if l == s} for s in sorted(set(labs))
            ]
            assert len(modules) == 7
            if k == 14:
                assert all(len(g) == 2 for g in modules)
            if sid == example:
                mats[str(k) + band] = np.stack(Z)
                mats[str(k) + "names"] = np.array(labels)
            for cond, h1, h2 in [("NP", 1, 4), ("P", 2, 3)]:
                for trial, z in [
                    ("A", (Z[h1 - 1] + Z[h2 - 1]) / 2),
                    (str(h1), Z[h1 - 1]),
                    (str(h2), Z[h2 - 1]),
                ]:
                    iu = np.triu_indices(k, 1)
                    w = z[iu]
                    idx = np.argsort(-w, kind="stable")
                    # Rank signed weights once, then binarize the strongest edges.
                    for cost in (5, 10, 15, 20, 25):
                        m = round(len(w) * cost / 100)
                        ix = idx[:m]
                        G = nx.Graph()
                        G.add_nodes_from(range(k))
                        G.add_edges_from(zip(iu[0][ix].tolist(), iu[1][ix].tolist()))

                        def q(parts, graph=G):
                            return nx.community.modularity(graph, parts, weight=None)

                        qs = [
                            q(nx.community.louvain_communities(G, weight=None, seed=s))
                            for s in range(5)
                        ]
                        fixed = q(modules)
                        l = sum(labs[i] == labs[j] for i, j in G.edges)
                        assert (
                            abs(
                                fixed
                                - (
                                    l / m
                                    - sum(
                                        (sum(G.degree(i) for i in c) / (2 * m)) ** 2
                                        for c in modules
                                    )
                                )
                            )
                            < 1e-10
                        )
                        rows.append(
                            [
                                sid,
                                group,
                                k,
                                band,
                                cond,
                                "A" if trial == "A" else "B",
                                trial,
                                cost,
                                m,
                                nx.number_of_isolates(G),
                                l,
                                fixed,
                                max(qs),
                                max(qs) - min(qs),
                                w[ix[-1]],
                                w[ix[-1]] == w[idx[m]],
                            ]
                        )
    if mats:
        np.savez("case.npz", **mats)
    return rows, used


if __name__ == "__main__":
    audit = json.loads(
        (v / "maintenance/final_cohort_audit_20261208_completed/audit.json").read_text()
    )
    groups = {
        a["subject_id"]: {"100s": "Young", "200s": "Older", "400s": "TaiChi"}[
            a["id_series"]
        ]
        for a in csv.DictReader(
            (v / "output/demographic_group_fc_display/participant_groups.csv").open(
                encoding="utf-8-sig"
            )
        )
    }
    example = os.environ.get("FC_EXAMPLE") or min(groups)
    if example not in groups:
        raise ValueError("Unknown FC_EXAMPLE")
    args = [
        (a["subject"], groups[a["subject"]], a["matrices"], example)
        for a in audit["runs"]
    ]
    assert len(args) == len(groups) == 51
    assert len({arg[0] for arg in args}) == 51
    rows = []
    used = []
    with ProcessPoolExecutor(4) as pool:
        for i, (a, b) in enumerate(pool.map(process, args)):
            rows.extend(a)
            used.extend(b)
            if i % 10 == 0:
                print(i, flush=True)
    Path("example.txt").write_text(example, encoding="utf8")
    df = pd.DataFrame(
        rows,
        columns=[
            "id",
            "group",
            "nodes",
            "band",
            "cond",
            "order",
            "trial",
            "cost",
            "m",
            "isolates",
            "inside",
            "fixed",
            "optimized",
            "seedRange",
            "cutoff",
            "tie",
        ],
    )
    assert len(df) == 6120 and len(used) == 816
    df.to_csv("graphs.csv", index=False)
    pd.DataFrame(used, columns=["id", "nodes", "band", "HC", "file", "sha256"]).to_csv(
        "inputs.csv", index=False
    )
    print(df.groupby("nodes").agg({"cutoff": "min", "tie": "sum", "seedRange": "mean"}))
    d = df.melt(
        id_vars=["id", "group", "nodes", "band", "cond", "order", "trial", "cost"],
        value_vars=["fixed", "optimized"],
        var_name="partition",
        value_name="Q",
    )
    keys = ["id", "group", "nodes", "band", "cond", "order", "partition"]
    a = d.groupby(keys + ["cost"], as_index=False).Q.mean()
    a.to_csv("per_cost.csv", index=False)
    b = a.groupby(keys, as_index=False).Q.mean()
    assert len(b) == 8 * 204
    b.to_csv("outcomes.csv", index=False)
