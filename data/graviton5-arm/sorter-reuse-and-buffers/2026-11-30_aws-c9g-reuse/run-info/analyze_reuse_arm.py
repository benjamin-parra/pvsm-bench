#!/usr/bin/env python3
"""Graviton5: IPS4o with a reused sorter vs PVSM (same session), and PP over {Zen 5, Graviton5} with the faster IPS4o variant."""
import os, sys, collections, csv, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(H); sys.path.insert(0, RES); import stats as S

def load(*files):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in files:
        f = os.path.join(RES, f); fl = S.failures(f)
        assert not any(v[0] for k, v in fl.items() if k[0] in ("pvsm", "ips4o_reuse")), (f, dict(fl))
        for r in S.read_rows(f):
            if r["algo"] in ("pvsm", "ips4o", "ips4o_reuse"):
                assert r["ok"]; g[(r["algo"], r["type"], r["dist"], r["n"])][r["proc"]].append(r["ns"])
    return {k: list(v.values()) for k, v in g.items()}

h = os.path.basename(H)
arm = load(h + "/arm_R1_M.csv", h + "/arm_R2_L.csv")
armo = load("2026-11-02_aws-c9g-main/A1_endpoint_scalable.csv")
armL = load("2026-11-02_aws-c9g-main/A4_L_scalable.csv")
armo.update(armL)
x = load("2026-11-29_aws-m8azn-metal-reuse/x86_R1_M.csv")
med = lambda v: np.median(np.concatenate(v))

def ratio(a, b):
    r = S.boot_median(a)[2] / S.boot_median(b)[2]
    return med(a) / med(b), *np.percentile(r, [2.5, 97.5])

print("type dist log2n | reuse/pvsm [CI] | old default/pvsm | pvsm new/old | PP default | PP reuse")
for k in sorted((k for k in arm if k[0] == "pvsm"), key=lambda k: (k[3] > 2**26, k[1], k[2])):
    c = k[1:]; p, u = arm[("pvsm",) + c], arm[("ips4o_reuse",) + c]; p0, d = armo[("pvsm",) + c], armo[("ips4o",) + c]
    a = ratio(u, p); o = med(d) / med(p0)
    line = "%s %s %d | %.3f [%.3f, %.3f] | %.3f | %.3f" % (c[0], c[1], np.log2(c[2]), *a, o, med(p) / med(p0))
    if ("pvsm",) + c in x:
        xr = med(x[("ips4o_reuse",) + c]) / med(x[("pvsm",) + c])
        pp = lambda ax, aa: 2 / (1 / min(1, ax) + 1 / min(1, aa))
        # x86 default/pvsm is above 1 in every cell, so its efficiency is 1
        line += " | %.3f | %.3f" % (pp(1, o), pp(min(xr, 9), min(a[0], o)))
    else:
        line += " | n_L: e=%.3f" % min(1, a[0], o)
    print(line)
