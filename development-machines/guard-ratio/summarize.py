#!/usr/bin/env python3
"""Summarize guard_ratio.csv: per (distribution, n) min-max over seeds."""
import csv, collections, sys
src = sys.argv[1] if len(sys.argv) > 1 else "guard_ratio.csv"
rows = list(csv.reader(l for l in open(src) if not l.startswith("#")))
h = rows[0]; R = [dict(zip(h, r)) for r in rows[1:]]
print(f"{len(R)} rows; inconsistent: {sum(r['consistent']=='0' for r in R)}")
g = collections.defaultdict(list)
for r in R: g[(r["dist"], int(r["n"]))].append(r)
ns = sorted({int(r["n"]) for r in R})
print("dist, n, guard_ratio(min-max), imb_median, imb_final, fired")
for d in dict.fromkeys(r["dist"] for r in R):
    for n in ns:
        v = g[(d, n)]
        f = lambda k: (min(float(x[k]) for x in v), max(float(x[k]) for x in v))
        gr, im, fi = f("guard_ratio"), f("imb_median"), f("imb_final")
        fired = sum(x["fired"] == "1" for x in v)
        print(f"{d:14s} 2^{n.bit_length()-1:<2d} {gr[0]:7.2f}-{gr[1]:7.2f} {im[0]:7.2f}-{im[1]:7.2f} {fi[0]:7.2f}-{fi[1]:7.2f} fired {fired}/{len(v)}")
