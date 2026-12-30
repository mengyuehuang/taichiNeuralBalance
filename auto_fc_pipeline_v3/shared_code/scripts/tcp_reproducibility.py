import csv
import hashlib
import json

import numpy as np
from paths import OUTPUT, TEMPLATES, V2, matrix_path

out = OUTPUT / "tcp_repro"
out.mkdir(parents=True, exist_ok=True)
v = V2
d = v / "output/TCP_output/reviewed_group_fc_display/comparison_old_new"
ref = json.loads((d / "comparison_metrics.json").read_text())
audit = json.loads(
    (v / "maintenance/final_cohort_audit_20261208_completed/audit.json").read_text()
)
verified = {
    matrix_path(m["file"]): m["sha256"] for a in audit["runs"] for m in a["matrices"]
}
ids = ref["participants"]
assert ids == audit["cohorts"]["TCP"] and len(set(ids)) == 18
rng = np.random.default_rng(20261121)
splits = np.stack([rng.permutation(18) for _ in range(500)])
summary = []
manifest = []
detail = []
web = {}
coeffs = {}
loo = []


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def loadrow(rec, k, labels):
    p = matrix_path(rec["file"])
    if k == 14:
        p = p.parent.parent / "matrices" / p.name.replace("_fc.npz", "_fc14.npz")
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if k == 100:
        assert h == rec["sha256"]
    if rec["version"] == "new":
        assert h == verified[p]
    manifest.append([str(p), h])
    with np.load(p) as z:
        orig = list(z["roi_names" if k == 14 else "parcel_names"].astype(str))
        if not labels:
            labels.extend(orig)
        assert set(orig) == set(labels) and len(set(orig)) == k
        idx = [orig.index(n) for n in labels]
        a = z[f"fc{k}_signed"][np.ix_(idx, idx)]
        assert (
            np.allclose(a, a.T) and np.isfinite(a).all() and np.max(abs(a)) < 1.000001
        )
        if k == 14:
            with np.load(matrix_path(rec["file"])) as pair:
                np.testing.assert_allclose(
                    a, pair["fc14_signed"][np.ix_(idx, idx)], atol=1e-10
                )
        z = np.arctanh(np.clip(a, -0.999999, 0.999999)).astype(float)
        np.fill_diagonal(z, np.nan)
        return z


records = {
    (s["band"], s["version"], s["subject"], s["block"]): s for s in ref["sources"]
}
for band in ["alpha", "beta"]:
    saved = np.load(d / f"{band}_comparison.npz")
    for k in [14, 100]:
        labels = [] if k == 14 else list(saved["parcel_names"].astype(str))
        iu = np.triu_indices(k, 1)
        edges = {}
        for ver in ["old", "new"]:
            data = np.stack(
                [
                    np.mean(
                        [
                            loadrow(records[band, ver, sid, hc], k, labels)
                            for hc in ["HC1", "HC2", "HC3", "HC4"]
                        ],
                        0,
                    )
                    for sid in ids
                ]
            )
            row = np.nanmean(data, 2)
            centered = (
                data
                - row[:, :, None]
                - row[:, None, :]
                + np.nanmean(data, axis=(1, 2))[:, None, None]
            )
            if k == 100:
                np.testing.assert_allclose(
                    centered, saved[ver + "_participants"], atol=1e-13, equal_nan=True
                )
            for method, a in [("centered", centered), ("uncentered", data)]:
                e = a[:, iu[0], iu[1]]
                edges[method, ver] = e
                coef = np.array(
                    [corr(e[p[:9]].mean(0), e[p[9:]].mean(0)) for p in splits]
                )
                l = [corr(t, (e.sum(0) - t) / 17) for t in e]
                assert np.isfinite(coef).all() and np.isfinite(l).all()
                key = f"{k}_{band}_{method}_{ver}"
                coeffs[key] = coef
                loo.append([key, *l])
                if k == 100 and method == "centered":
                    orig = ref["metrics"][band][ver]
                    np.testing.assert_allclose(
                        [np.median(coef), np.median(l)],
                        [orig["subject_split_median"], orig["leave_one_out_median"]],
                        atol=1e-12,
                        rtol=0,
                    )
                if k == 14 and method == "centered":
                    web[key] = e.tolist()
        for method in ["centered", "uncentered"]:
            x, y = [edges[method, ver] for ver in ["old", "new"]]
            old, new = [coeffs[f"{k}_{band}_{method}_{ver}"] for ver in ["old", "new"]]
            lo, ln = [
                np.median([corr(t, (e.sum(0) - t) / 17) for t in e]) for e in [x, y]
            ]
            r = corr(x.mean(0), y.mean(0))
            if k == 100 and method == "centered":
                assert abs(r - ref["metrics"][band]["old_new_edge_r"]) < 1e-12
            summary.append(
                [
                    k,
                    band,
                    method,
                    np.median(old),
                    np.median(new),
                    np.median(new) - np.median(old),
                    *np.percentile(old, [5, 95]),
                    *np.percentile(new, [5, 95]),
                    lo,
                    ln,
                    r,
                ]
            )
            print(k, band, method, *[round(float(n), 4) for n in summary[-1][3:]])
        if k == 14:
            web["labels"] = labels


def write(name, rows):
    with (out / (name + ".csv")).open("w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(rows)


write(
    "summary",
    [
        [
            "regions",
            "band",
            "method",
            "old",
            "new",
            "delta_medians",
            "old_p05",
            "old_p95",
            "new_p05",
            "new_p95",
            "loo_old",
            "loo_new",
            "old_vs_new",
        ],
        *summary,
    ],
)
write(
    "splits",
    [
        ["split", "A", "B", *coeffs],
        *[
            [
                i + 1,
                " ".join(ids[j] for j in p[:9]),
                " ".join(ids[j] for j in p[9:]),
                *[c[i] for c in coeffs.values()],
            ]
            for i, p in enumerate(splits)
        ],
    ],
)
write("loo", [["analysis", *ids], *loo])
write("manifest", [["source", "sha256"], *manifest])
web.update(splits=splits.tolist(), summary=summary)
if (TEMPLATES / "tcp.template").exists():
    (out / "TCP.html").write_text(
        (TEMPLATES / "tcp.template")
        .read_text(encoding="utf8")
        .replace("/*DATA*/", json.dumps(web, allow_nan=False)),
        encoding="utf8",
    )
for g in ["100s", "200s", "400s"]:
    for band in ["alpha", "beta"]:
        a = np.load(
            v / f"output/demographic_group_fc_display/{g}_{band}_pairwise_group_fc.npz"
        )
        print(
            g,
            band,
            a["centered_fisher_z"][0, 1],
            a["centered_fisher_z"][0, 50],
            a["parcel_names"][50],
        )
