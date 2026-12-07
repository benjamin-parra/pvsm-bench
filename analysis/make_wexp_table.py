#!/usr/bin/env python3
"""make_wexp_table.py: median time per key of a Windows campaign with exponential keys (Wexp.csv), as the LaTeX table
of the supplement and a text summary.

    python3 analysis/make_wexp_table.py <Wexp.csv> <table.tex> <origami impl> <k>[,<k>...]
    e.g. data/.../2026-12-07_aws-m8a16x-win-exp512/Wexp/Wexp.csv table.tex origami_fix2_512 16
"""
import csv, collections, statistics as st, sys
src, out, impl, ks = sys.argv[1], sys.argv[2], sys.argv[3], [int(k) for k in sys.argv[4].split(",")]
rows = list(csv.DictReader(open(src)))
assert all(r["sorted_ok"] == "1" and r["fp_ok"] == "1" for r in rows), "an output was not sorted or not a permutation"
cell = collections.defaultdict(list)
for r in rows:
    k = int(r["param"]) if r["impl"].startswith("origami") else 0
    cell[(r["data"].split(":")[1], int(r["n"]), r["impl"], k, int(r["threads"]))].append(float(r["ns_per_elem"]))
med = {k: st.median(v) for k, v in cell.items()}
head = "$n$ & Threads & \\pvsm & " + " & ".join("$k=%d$" % k for k in ks) + " & Ratio \\\\"
L = ["\\begin{tabular}{@{}rr" + "r" * (len(ks) + 2) + "@{}}", r"\toprule", head, r"\midrule"]
ratios = []
for n in (1 << 26, 1 << 30):
    for T in (1, 2, 4, 8, 16, 32):
        p = med[("exponential", n, "pvsm", 0, T)]; o = [med[("exponential", n, impl, k, T)] for k in ks]
        ratios.append(min(o) / p)
        L.append("$2^{%d}$ & %d & %.3f & %s & %.2f \\\\" % (n.bit_length() - 1, T, p, " & ".join("%.3f" % x for x in o), min(o) / p))
L += [r"\bottomrule", r"\end{tabular}"]
open(out, "w").write("\n".join(L) + "\n")
print("rows %d, all outputs verified; ratio best Origami / PVSM from %.2f to %.2f" % (len(rows), min(ratios), max(ratios)))
for T in (16, 32):
    p = med[("uniform", 1 << 26, "pvsm", 0, T)]
    o = [v for (d, n, i, k, t), v in med.items() if d == "uniform" and n == 1 << 26 and i == "origami" and t == T]
    f = [med[("uniform", 1 << 26, impl, k, T)] for k in ks]
    print("uniform 2^26, %d threads: pvsm %.3f, origami (as published) %s, %s %s ns per key" % (T, p, ", ".join("%.3f" % x for x in o), impl, ", ".join("%.3f" % x for x in f)))
