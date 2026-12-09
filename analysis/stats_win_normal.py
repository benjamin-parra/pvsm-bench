#!/usr/bin/env python3
"""stats_win_normal.py: the numbers of the paper about Origami on normal keys (Windows, campaign m8a16x-win-normal2).

    python3 stats_win_normal.py        (run it from build/flat, see run_pipeline.sh)

Prints: how many repetitions were correct, the ratio best-Origami / PVSM in the anchor cells, how far the normal-key
times are from the uniform times that earlier sessions measured at the same cells (largest difference), and the uniform
control of the same session against the exponential session.
"""
import csv, statistics as st, collections
def load(p): return list(csv.DictReader(open(p)))
NO = load("2026-12-09_aws-m8a16x-win-normal2/Wnormal.csv"); W1 = load("2026-11-02_aws-m8a16x-win-W1/W1.csv"); EX = load("2026-12-07_aws-m8a16x-win-exp512/Wexp.csv")
def med(rows, impl, dist, n, T, k=None):
    v = [float(x["ns_per_elem"]) for x in rows if x["impl"] == impl and x["data"].split(":")[1] == dist and int(x["n"]) == n and int(x["threads"]) == T and (k is None or int(x["param"]) == k)]
    return st.median(v) if v else None
ok = sum(x["sorted_ok"] == "1" and x["fp_ok"] == "1" for x in NO)
print("repetitions: %d, sorted and a permutation of the input: %d" % (len(NO), ok))
rat = []
for n in (1 << 26, 1 << 30):
    for T in (1, 2, 4, 8, 16, 32):
        p = med(NO, "pvsm", "normal", n, T); o = med(NO, "origami_fix2_512", "normal", n, T)
        if p: rat.append(o / p); print("normal 2^%d T=%2d: PVSM %.3f, Origami %.3f, ratio %.2f" % (n.bit_length() - 1, T, p, o, o / p))
print("ratio from %.2f to %.2f over %d anchor cells" % (min(rat), max(rat), len(rat)))
dp = []; do = []
for n in (1 << 26, 1 << 30):
    for T in (1, 2, 4, 8, 16, 32):
        p = med(NO, "pvsm", "normal", n, T)
        if p:
            u = med(W1, "pvsm", "uniform", n, T); dp.append(abs(p / u - 1)); 
        o = med(NO, "origami_fix2_512", "normal", n, T)
        u = med(W1, "origami", "uniform", n, T, 16)
        if u: do.append(abs(o / u - 1))
        if n == 1 << 26 and T in (16, 32):
            u2 = med(EX, "origami_fix2_512", "uniform", n, T)
            if u2: do.append(abs(o / u2 - 1))
print("largest distance to the uniform times of earlier sessions: PVSM %.1f%%, Origami %.1f%%" % (100 * max(dp), 100 * max(do)))
print("uniform control, same session, 2^26, 32 threads: PVSM %.3f, Origami (changed) %.3f; exponential session: %.3f and %.3f" % (
    med(NO, "pvsm", "uniform", 1 << 26, 32), med(NO, "origami_fix2_512", "uniform", 1 << 26, 32), med(EX, "pvsm", "uniform", 1 << 26, 32), med(EX, "origami_fix2_512", "uniform", 1 << 26, 32)))
