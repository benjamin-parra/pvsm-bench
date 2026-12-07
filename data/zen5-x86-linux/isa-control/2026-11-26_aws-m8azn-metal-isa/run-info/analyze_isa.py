#!/usr/bin/env python3
"""ISA control (T11b): AVX2 time over AVX-512 time per cell, medians and 95% hierarchical bootstrap of stats.py."""
import csv, os, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from stats import boot_median

def load(path):
    d = collections.defaultdict(lambda: collections.defaultdict(list)); bad = 0
    for r in csv.DictReader(open(path)):
        bad += r["verified"] != "1"
        d[(r["algo"], r["type"], int(r["n"]), int(r["threads"]))][r["run_id"]].append(float(r["ns_per_elem"]))
    return {k: list(v.values()) for k, v in d.items()}, bad

def compare(a2, a5):
    for k in sorted(a5, key=lambda k: (k[0], k[3] != 1, k[1], k[2])):
        m2 = np.median(sum(a2[k], [])); m5 = np.median(sum(a5[k], []))
        s = boot_median(a2[k])[2] / boot_median(a5[k])[2]
        yield k, len(a5[k]), m5, m2, m2 / m5, np.percentile(s, 2.5), np.percentile(s, 97.5)

def show(title, p2, p5):
    a2, b2 = load(p2); a5, b5 = load(p5)
    print(f"== {title} (filas no verificadas: avx2={b2} avx512={b5})")
    for k, P, m5, m2, q, lo, hi in compare(a2, a5):
        if k in a2: print(f"{k[0]:8s} {k[1]} 2^{k[2].bit_length()-1} T={k[3]:2d} P={P}  avx512={m5:.3f} avx2={m2:.3f}  ratio={q:.3f} [{lo:.3f}, {hi:.3f}]")

show("T11b (esta corrida)", f"{HERE}/T11b_avx2.csv", f"{HERE}/T11b_avx512.csv")
