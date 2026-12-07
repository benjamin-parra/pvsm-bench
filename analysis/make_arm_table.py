#!/usr/bin/env python3
"""make_arm_table.py: the Graviton5 endpoint table of the paper, with performance portability (PP) per cell.

    python3 analysis/make_arm_table.py cells.csv ratios.csv table.tex [verdicts.csv]

Per cell (type, distribution) and size (n_M, n_L):
  efficiency on a platform  e = min(1, rival time / PVSM time), the rival being the best of the primary specific sorters
  (Zen 5: IPS4o with a reused sorter and x86-simd-sort, the one closest to PVSM; Graviton5: IPS4o with a reused sorter)
  P-bar = arithmetic mean of the two efficiencies (Marowka), the metric of the paper; PP = their harmonic mean (Pennycook,
  the plan's metric, kept for the deviation). Each 95 % interval comes from the interval of each ratio, since both grow with each.
  verdict against 0.8: holds (lower limit >= 0.8), fails (upper limit < 0.8), undecided otherwise.
"""
import csv, sys
cells_p, ratios_p, out = sys.argv[1], sys.argv[2], sys.argv[3]
cells = list(csv.DictReader(open(cells_p))); ratios = list(csv.DictReader(open(ratios_p)))
TY = ["u32", "f32", "u64", "f64"]; DI = ["uniform", "exponential", "almost_sorted"]
LAB = {"uniform": "uniform", "exponential": "exponential", "almost_sorted": "almost sorted"}
def size_ok(n, which): return n <= 1 << 25 if which == "M" else n >= 1 << 29
def ratio(camps, algo, t, d, which):
    for camp, tier in camps:
        for x in ratios:
            if x["campaign"] == camp and x["tier"] == tier and x["algo"] == algo and x["type"] == t and x["dist"] == d and x["status"] == "ok" and size_ok(int(x["n"]), which):
                return float(x["ratio_over_ref"]), float(x["ci_lo"]), float(x["ci_hi"])
    return None
def med(camp, tier, algo, t, d, which):
    for x in cells:
        if x["campaign"] == camp and x["tier"] == tier and x["algo"] == algo and x["type"] == t and x["dist"] == d and x["status"] == "ok" and size_ok(int(x["n"]), which):
            return float(x["median"])
ARM = {"M": [("c9g-reuse", "arm_R1_M")], "L": [("c9g-reuse-L", "arm_R3"), ("c9g-reuse-U", "arm_R4"), ("c9g-reuse", "arm_R2_L")]}
X86 = {"M": [("m8azn-metal-reuse", "x86_R1_M")], "L": [("m8azn-metal-reuse", "x86_R2_L")]}
XSS = {"M": [("m8azn-metal-main", "T1_M")], "L": [("m8azn-metal-main", "T1_L")]}
e = lambda r: min(1.0, r)
pp = lambda a, b: 2 / (1 / a + 1 / b)
pbar = lambda a, b: (a + b) / 2
def pp_cell(t, d, which, f=pbar):
    a = ratio(ARM[which], "ips4o_reuse", t, d, which); xi = ratio(X86[which], "ips4o_reuse", t, d, which); xx = ratio(XSS[which], "xss_omp", t, d, which)
    x = min(xi, xx, key=lambda z: z[0])
    p, lo, hi = (f(e(x[i]), e(a[i])) for i in range(3))
    return a[0], p, lo, hi, ("holds" if lo >= 0.8 else "fails" if hi < 0.8 else "undecided")
L = [r"\begin{tabular}{@{}ll rrr rr rr@{}}", r"\toprule",
     r"Type & Distribution & \pvsm sc. & \pvsm 128 & IPS$^4$o & $r_M$ & $r_L$ & $\PB_M$ & $\PB_L$ \\", r"\midrule"]
verd = [["type", "dist", "size", "ratio_arm", "pbar", "pbar_lo", "pbar_hi", "verdict", "pp", "pp_lo", "pp_hi", "verdict_pp"]]
for t in TY:
    for i, d in enumerate(DI):
        sc = med("c9g-main", "A1_endpoint_scalable", "pvsm", t, d, "M"); fx = med("c9g-main", "A1_endpoint_fixed128", "pvsm", t, d, "M"); ip = med("c9g-reuse", "arm_R1_M", "ips4o_reuse", t, d, "M")
        v = [sc, fx, ip]; best = min(v)
        cs = ["\\textbf{%.3f}" % x if x == best else "%.3f" % x for x in v]
        rM, pM, loM, hiM, vM = pp_cell(t, d, "M"); rL, pL, loL, hiL, vL = pp_cell(t, d, "L")
        for w, (r, p, lo, hi, vv) in (("M", (rM, pM, loM, hiM, vM)), ("L", (rL, pL, loL, hiL, vL))):
            q = pp_cell(t, d, w, pp)
            verd.append([t, d, w, "%.4f" % r, "%.4f" % p, "%.4f" % lo, "%.4f" % hi, vv, "%.4f" % q[1], "%.4f" % q[2], "%.4f" % q[3], q[4]])
        fmt = lambda p, vv: "\\textbf{%.2f}" % p if vv == "fails" else "%.2f" % p
        L.append("%s & %s & %s & %s & %s & %.2f & %.2f & %s & %s \\\\" % (t if i == 0 else "", LAB[d], cs[0], cs[1], cs[2], rM, rL, fmt(pM, vM), fmt(pL, vL)))
    if t != TY[-1]: L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}"]
open(out, "w").write("\n".join(L) + "\n")
if len(sys.argv) > 4: csv.writer(open(sys.argv[4], "w", newline="")).writerows(verd)
import collections
print("H2 over the 24 cells, P-bar:", dict(collections.Counter(r[7] for r in verd[1:])), " PP:", dict(collections.Counter(r[11] for r in verd[1:])))
for r in verd[1:]:
    if r[7] != "holds": print("  %s %s n%s  P-bar %s [%s, %s] %s" % (r[0], r[1], r[2], r[4], r[5], r[6], r[7]))
