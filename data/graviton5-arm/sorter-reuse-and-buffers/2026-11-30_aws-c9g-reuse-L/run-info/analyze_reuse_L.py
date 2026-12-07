#!/usr/bin/env python3
"""Graviton5, remaining n_L endpoint cells: IPS4o (reused sorter) vs PVSM, and PP over {Zen 5, Graviton5}."""
import os, sys, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(H); sys.path.insert(0, RES); import stats as S
def load(*fs):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in fs:
        f = os.path.join(RES, f)
        assert not any(v[0] for k, v in S.failures(f).items() if k[0] in ("pvsm", "ips4o_reuse")), f
        for r in S.read_rows(f):
            assert r["ok"]; g[(r["algo"], r["type"], r["dist"], r["n"])][r["proc"]].append(r["ns"])
    return {k: list(v.values()) for k, v in g.items()}
a = load(os.path.basename(H) + "/arm_R3.csv", "2026-11-30_aws-c9g-reuse/arm_R2_L.csv", "2026-11-30_aws-c9g-reuse-U/arm_R4.csv")
# u64 uniform and u32 uniform were measured in other sessions, each with PVSM as control.
x = load("2026-11-29_aws-m8azn-metal-reuse/x86_R2_L.csv")
med = lambda v: float(np.median(np.concatenate(v)))
print("type dist log2n | reuse/pvsm ARM [CI] | reuse/pvsm x86 | PP [CI from the ARM ratio]")
for k in sorted(k for k in a if k[0] == "pvsm"):
    c = k[1:]; u = ("ips4o_reuse",) + c
    r = S.boot_median(a[u])[2] / S.boot_median(a[k])[2]; m = med(a[u]) / med(a[k]); lo, hi = np.percentile(r, [2.5, 97.5])
    xr = med(x[u]) / med(x[k]); pp = lambda e: 2 / (1 / min(1, xr) + 1 / min(1, e))
    print(c[0], c[1], int(np.log2(c[2])), "| %.3f [%.3f, %.3f] | %.3f | %.3f [%.3f, %.3f]" % (m, lo, hi, xr, pp(m), pp(lo), pp(hi)))
