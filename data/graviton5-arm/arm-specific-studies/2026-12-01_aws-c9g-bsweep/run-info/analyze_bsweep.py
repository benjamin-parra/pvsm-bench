#!/usr/bin/env python3
"""Graviton5: automatic B against its neighbours. Ratio = explicit B time / automatic time (below one: the neighbour is
faster, a miss for the rule), hierarchical bootstrap of results/stats.py. usage: analyze_bsweep.py <result dir>"""
import os, sys, csv, collections, numpy as np
D = os.path.abspath(sys.argv[1]); sys.path.insert(0, os.path.dirname(D)); import stats as S
g = collections.defaultdict(lambda: collections.defaultdict(list)); b = collections.defaultdict(set); dg = collections.defaultdict(set)
for f in sorted(x for x in os.listdir(D) if x.endswith(".csv") and x.startswith("arm_")):
    assert not any(v[0] for v in S.failures(os.path.join(D, f)).values()), f
    for r in csv.DictReader(open(os.path.join(D, f))):
        assert r["verified"] == "1"; c = (r["type"], int(r["n"])); k = c + (r["algo"],)
        g[k][r["run_id"]].append(float(r["ns_per_elem"])); b[k].add(r["buckets"]); dg[c + (r["seed"],)].add(r["out_digest"])
assert all(len(v) == 1 for v in dg.values()), "salidas distintas entre valores de B"
for c in sorted({k[:2] for k in g}):
    a = list(g[c + ("pvsm",)].values()); am = float(np.median(np.concatenate(a)))
    print(f"{c[0]} 2^{c[1].bit_length()-1} auto B={'/'.join(sorted(b[c+('pvsm',)]))}: {am:.4f} ns/key  ({len(a)} procesos x {len(a[0])})")
    for k in sorted((k for k in g if k[:2] == c and k[2] != "pvsm"), key=lambda k: int(k[2][6:])):
        x = list(g[k].values()); r = S.boot_median(x)[2] / S.boot_median(a)[2]; m = float(np.median(np.concatenate(x)))
        print(f"   B={k[2][6:]:>3}: {m:.4f}  / auto = {m/am:.3f} [%.3f, %.3f]" % tuple(np.percentile(r, [2.5, 97.5])))
