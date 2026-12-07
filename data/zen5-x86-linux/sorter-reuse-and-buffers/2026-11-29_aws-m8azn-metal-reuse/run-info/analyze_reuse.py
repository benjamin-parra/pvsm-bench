#!/usr/bin/env python3
"""IPS4o with a reused sorter vs PVSM, same session (24 endpoint cells), with the bootstrap of results/stats.py.
Columns: reuse/pvsm (same session), default/pvsm (T1, 2026-11-02), pvsm drift against T1, saving of reuse over T1 default, energy ratios."""
import os, sys, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(H); sys.path.insert(0, RES); import stats as S
T1 = os.path.join(RES, "2026-11-02_aws-m8azn-metal-main")

def load(files):
    g = collections.defaultdict(lambda: collections.defaultdict(list)); e = collections.defaultdict(list)
    for f in files:
        assert not any(v[0] for v in S.failures(f).values()), f
        for r in S.read_rows(f):
            assert r["ok"]; k = (r["algo"], r["type"], r["dist"], r["n"])
            g[k][r["proc"]].append(r["ns"]); e[k].append(r["uj"] * 1e3 / r["n"])
    return {k: list(v.values()) for k, v in g.items()}, {k: np.median(v) for k, v in e.items()}

new, en = load([os.path.join(H, f) for f in ("x86_R1_M.csv", "x86_R2_L.csv")])
old, eo = load([os.path.join(T1, f) for f in ("T1_M.csv", "T1_L.csv")])
med = lambda x: np.median(np.concatenate(x))

def ratio(a, b):
    r = S.boot_median(a)[2] / S.boot_median(b)[2]
    return "%.3f [%.3f, %.3f]" % (med(a) / med(b), *np.percentile(r, [2.5, 97.5]))

print("type dist log2n | reuse/pvsm | T1 default/pvsm | pvsm new/T1 | saving ms | energy reuse/pvsm | energy T1 default/pvsm")
for k in sorted((k for k in new if k[0] == "pvsm"), key=lambda k: (k[3] > 2**26, k[1], k[2])):
    c = k[1:]; p, u, d, p0 = new[("pvsm",) + c], new[("ips4o_reuse",) + c], old[("ips4o",) + c], old[("pvsm",) + c]
    print(c[0], c[1], int(np.log2(c[2])), "|", ratio(u, p), "|", ratio(d, p0), "| %.3f" % (med(p) / med(p0)),
          "| %.2f" % ((med(d) - med(u)) * c[2] / 1e6),
          "| %.2f" % (en[("ips4o_reuse",) + c] / en[("pvsm",) + c]), "| %.2f" % (eo[("ips4o",) + c] / eo[("pvsm",) + c]))
