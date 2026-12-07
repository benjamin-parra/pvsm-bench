#!/usr/bin/env python3
"""summarize.py: relative time of each (L1, L2) pair against the base (no override), geometric mean over the 7 cells.
Usage: python3 -I summarize.py > summary.txt   (run in this directory)"""
import csv, glob, math, statistics as st, collections
proc = collections.defaultdict(dict)
bad = 0
for f in sorted(glob.glob("M4_*.csv")):
    name = f[3:-4]
    for x in csv.DictReader(open(f)):
        bad += x["verified"] != "1"
        k = (x["type"], x["dist"], int(x["n"]))
        proc[k].setdefault(name, {}).setdefault(x["run_id"], []).append(float(x["ns_per_elem"]))
print(f"rows not verified: {bad}")
rel = collections.defaultdict(dict); med = {}
for k, d in proc.items():
    m = {n: st.median([v for r in rs.values() for v in r]) for n, rs in d.items()}
    med[k] = m
    base = math.sqrt(m["base_start"] * m["base_end"])
    for n, v in m.items(): rel[n][k] = v / base
gm = lambda xs: math.exp(st.mean(math.log(x) for x in xs))
L1 = [16, 32, 64, 128, 256]; L2 = [1024, 2048, 4096, 8192, 16384, 32768]
print("\nGeometric mean over the 7 cells of time / time of the base (no override). rows L1 (items), columns L2 (items):")
print("L1\\L2 " + " ".join(f"{l:>6}" for l in L2))
for l1 in L1: print(f"{l1:>5} " + " ".join(f"{gm(rel[f'L1_{l1}_L2_{l2}'].values()):6.3f}" for l2 in L2))
print("\nMean over L2 of each L1 row: " + ", ".join(f"L1={l1}: {st.mean(gm(rel[f'L1_{l1}_L2_{l2}'].values()) for l2 in L2):.3f}" for l1 in L1))
print(f"Drift base_end / base_start (geometric mean): {gm(rel['base_end'][k] / rel['base_start'][k] for k in rel['base_end']):.3f}")
print(f"Default as explicit override (32, 4096) / base: {gm(rel['L1_32_L2_4096'].values()):.3f}")
print("\nPer cell, ns per key (median of 3 processes x 5 repetitions): base_start, base_end, default (32,4096), best pair of the grid")
for k in sorted(med):
    m = med[k]; g = {n: v for n, v in m.items() if n.startswith("L1_")}; b = min(g, key=g.get)
    print(f"{k[0]} {k[1]:>5} n=2^{int(math.log2(k[2])):<2} base {m['base_start']:.3f} / {m['base_end']:.3f}  default {m['L1_32_L2_4096']:.3f}  best {b} {g[b]:.3f}")
print("\nSpread between the 3 processes of base_start (ns per key):")
for k, d in sorted(proc.items()):
    p = [st.median(v) for v in d["base_start"].values()]
    print(f"{k[0]} {k[1]:>5} n=2^{int(math.log2(k[2])):<2} " + " ".join(f"{x:.3f}" for x in p) + f"  (range {100*(max(p)/min(p)-1):.1f}%)")
