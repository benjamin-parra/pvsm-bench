#!/usr/bin/env python3
"""VMM original vs VMM with constant-index shuffles, both GCC 14.2, Zen 5 (m8a.xlarge, 4 cores, same session).
Ratio = modified time / original time (below one: faster), hierarchical bootstrap of results/stats.py."""
import os, sys, csv, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); import stats as S
def load(tag, c):
    f = os.path.join(H, f"{tag}_{c}.csv"); g = collections.defaultdict(lambda: collections.defaultdict(list)); ph = collections.defaultdict(list); dg = collections.defaultdict(set)
    assert not any(v[0] for v in S.failures(f).values()), f
    for r in csv.DictReader(open(f)):
        assert r["verified"] == "1"; k = (r["algo"], r["type"], int(r["n"]))
        g[k][r["run_id"]].append(float(r["ns_per_elem"])); dg[(r["type"], r["n"], r["seed"], r["run_id"] if False else "")].add(r["out_digest"])
        if r.get("phase_ns"): ph[k].append([int(v) / int(r["n"]) for v in r["phase_ns"].split(";")])
    return {k: list(v.values()) for k, v in g.items()}, ph, dg
med = lambda v: float(np.median(np.concatenate(v)))
def ratio(a, b):
    r = S.boot_median(a)[2] / S.boot_median(b)[2]; return "%.3f [%.3f, %.3f]" % (med(a) / med(b), *np.percentile(r, [2.5, 97.5]))
for tag in ("K", "S"):
    G, pg, dg = load(tag, "orig"); C, pc, dc = load(tag, "shuf"); assert all(dg[k] == dc[k] for k in dg), "salidas distintas"
    print(f"== {tag}: algo type log2n | orig ns/key | shuf ns/key | shuf/orig [95%]")
    for k in sorted(G, key=lambda k: (k[1], k[2], k[0])):
        print(k[0], k[1], int(np.log2(k[2])), "| %.3f | %.3f |" % (med(G[k]), med(C[k])), ratio(C[k], G[k]))
    if tag == "S":
        print("== phases (median ns/key): type log2n | phase orig -> shuf (ratio)")
        for k in sorted(pg, key=lambda k: (k[1], k[2])):
            a = np.median(np.array(pg[k]), axis=0); b = np.median(np.array(pc[k]), axis=0)
            print(k[1], int(np.log2(k[2])), " | ".join("%s %.3f->%.3f (%.2f)" % (n, a[i], b[i], b[i] / a[i]) for i, n in ((0, "block sort"), (4, "merge"))), "| rest %.3f->%.3f" % (a[1:4].sum(), b[1:4].sum()))
O = load("K", "orig")[0]; N = load("K", "shuf")[0]
print("== kernel variants over bin_intr_opt of the same build")
for t, n in sorted({k[1:] for k in O}):
    o = ("bin_intr_opt", t, n)
    print(t, int(np.log2(n)), "| orig: " + " ".join("%s %.2f" % (a, med(O[(a, t, n)]) / med(O[o])) for a in ("bin_hwy", "bin_hwy_shuf", "vmm")),
          "| shuf: " + " ".join("%s %.2f" % (a, med(N[(a, t, n)]) / med(N[o])) for a in ("bin_hwy", "bin_hwy_shuf", "vmm")))
