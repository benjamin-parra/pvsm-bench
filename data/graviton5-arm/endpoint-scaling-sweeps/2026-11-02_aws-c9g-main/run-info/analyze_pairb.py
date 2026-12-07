#!/usr/bin/env python3
"""Pair (b): PVSM scalable SVE / fixed 128 bit on the 12 endpoint cells, with the bootstrap of results/stats.py."""
import os, sys, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); import stats as S

def load(name):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in S.read_rows(os.path.join(H, name)):
        assert r["ok"]
        if r["algo"] == "pvsm": g[(r["type"], r["dist"], r["n"], r["threads"])][r["proc"]].append(r["ns"])
    return {k: list(v.values()) for k, v in g.items()}

s, f = load("A1_endpoint_scalable.csv"), load("A1_endpoint_fixed128.csv")
for k in sorted(set(s) & set(f)):
    r = S.boot_median(s[k])[2] / S.boot_median(f[k])[2]
    m = np.median(np.concatenate(s[k])) / np.median(np.concatenate(f[k]))
    print(*k, "%.4f [%.4f, %.4f]" % (m, *np.percentile(r, [2.5, 97.5])))
