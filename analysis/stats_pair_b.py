#!/usr/bin/env python3
"""H3, pair (b): PVSM with the width-agnostic SVE target against the fixed 128-bit target on Graviton5 (64 threads, n_M).

Writes pair_b.csv with, for the 12 endpoint cells, the ratio of the times (scalable / fixed 128) and its two-sided 95% interval
(hierarchical bootstrap). H3 holds for a cell when the upper end is below 1.1.
Run from the flat view (run_pipeline.sh does it): python3 stats_pair_b.py
"""
import collections, csv, os
import numpy as np
import stats

HERE = os.path.dirname(os.path.abspath(__file__))
stats.rng = np.random.default_rng(20261207)
CAMP = "2026-11-02_aws-c9g-main"
NM = {"u32": 1 << 25, "f32": 1 << 25, "u64": 1 << 24, "f64": 1 << 24}


def load(tier):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in stats.read_rows(os.path.join(HERE, CAMP, tier + ".csv")):
        g[(r["algo"], r["type"], r["dist"], r["n"], r["threads"])][r["proc"]].append(r["ns"])
    return {k: [list(v) for v in d.values()] for k, d in g.items()}


def main():
    sc, fx = load("A1_endpoint_scalable"), load("A1_endpoint_fixed128")
    rows = []
    for t in ("u32", "f32", "u64", "f64"):
        for d in ("uniform", "exponential", "almost_sorted"):
            k = ("pvsm", t, d, NM[t], 64)
            a, b = sc[k], fx[k]
            ra = stats.boot_median(a)[2] / stats.boot_median(b)[2]
            med = float(np.median(np.concatenate([np.asarray(x) for x in a])) / np.median(np.concatenate([np.asarray(x) for x in b])))
            rows.append(dict(type=t, dist=d, ratio=round(med, 3), lower=round(float(np.percentile(ra, 2.5)), 3), upper=round(float(np.percentile(ra, 97.5)), 3)))
    with open(os.path.join(HERE, "pair_b.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    r = [x["ratio"] for x in rows]
    print("pair_b.csv: ratio %.2f-%.2f, median %.2f; upper limit below 1.1 in %d of 12" % (min(r), max(r), np.median(r), sum(x["upper"] < 1.1 for x in rows)))
    for x in rows:
        if x["upper"] >= 1.1:
            print("   undecided: %s %s ratio %.3f [%.3f, %.3f]" % (x["type"], x["dist"], x["ratio"], x["lower"], x["upper"]))


if __name__ == "__main__":
    main()
