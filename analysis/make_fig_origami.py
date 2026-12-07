#!/usr/bin/env python3
"""make_fig_origami.py: Figure 8 of the paper (PVSM against Origami on Windows, column width).

    python3 analysis/make_fig_origami.py cells.csv out_prefix

Lines: u32 uniform keys, campaign m8a16x-win-W1 (Origami as published, AVX-512, k = 4 and 16) and PVSM.
Hollow markers: u32 exponential keys, campaign m8a16x-win-exp512 (PVSM and Origami with the changes for repeated keys, AVX-512, k = 16).
"""
import csv, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
cells_p, out = sys.argv[1], sys.argv[2]
C = {}
for r in csv.DictReader(open(cells_p)):
    if r["status"] == "ok": C[(r["campaign"], r["algo"], r["type"], r["dist"], int(r["n"]), int(r["threads"]))] = r
def series(camp, algo, dist, n):
    ths = sorted(k[5] for k in C if k[:5] == (camp, algo, "u32", dist, n))
    rs = [C[(camp, algo, "u32", dist, n, T)] for T in ths]
    return ths, np.array([float(r["median"]) for r in rs]), np.array([float(r["ci_lo"]) for r in rs]), np.array([float(r["ci_hi"]) for r in rs])
BLUE = "#0072B2"
rc = {"font.size": 7, "axes.titlesize": 7.2, "legend.fontsize": 6.4, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
      "axes.grid": True, "grid.alpha": .25, "grid.linewidth": .4, "savefig.bbox": "tight", "legend.frameon": False}
with plt.rc_context(rc):
    fig, axs = plt.subplots(2, 1, figsize=(3.45, 3.3), sharex=True)
    store = {}
    for ax, n, t in zip(axs, (1 << 26, 1 << 30), ("n=2^26", "n=2^30")):
        for camp, algo, dist, lab, col, mk, ls in (("m8a16x-win-W1", "pvsm", "uniform", "PVSM", BLUE, "o", "-"),
                                                   ("m8a16x-win-W1", "origami_k4", "uniform", "Origami k=4", "#000000", "*", ":"),
                                                   ("m8a16x-win-W1", "origami_k16", "uniform", "Origami k=16", "#555555", "*", "--")):
            ths, m, lo, hi = series(camp, algo, dist, n)
            ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=col, marker=mk, ms=4, lw=1, ls=ls, capsize=1.5, label=lab)
            store[(algo, n)] = dict(zip(ths, m))
        for camp, algo, lab, col, mk in (("m8a16x-win-exp512", "pvsm", "PVSM, exponential", BLUE, "o"), ("m8a16x-win-exp512", "origami_fix2_512_k16", "Origami fixed, exponential", "#D55E00", "*")):
            ths, m, lo, hi = series(camp, algo, "exponential", n)
            ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=col, marker=mk, mfc="none", ms=5, lw=0, elinewidth=.7, capsize=1.2, label=lab)
            store[(algo + "_exp", n)] = dict(zip(ths, m))
        # numbers: PVSM below the lower of its two curves, Origami above the higher of its curves, so no number sits on a marker
        for T in (1, 4, 16, 32):
            pv = min(store[("pvsm", n)][T], store[("pvsm_exp", n)][T]); og = max(store[("origami_k16", n)][T], store[("origami_fix2_512_k16_exp", n)][T], store[("origami_k4", n)][T])
            ax.annotate("%.2g" % store[("pvsm", n)][T], (T, pv), textcoords="offset points", xytext=(0, -11), ha="center", fontsize=5.6, color=BLUE)
            ax.annotate("%.2g" % store[("origami_k16", n)][T], (T, og), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=5.6, color="#555555")
        ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_ylim(0.075, 28); ax.set_ylabel("ns / element")
        ax.set_title("Windows (Zen 5), u32, " + t)
    axs[1].set_xlabel("threads")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.995), columnspacing=1.2, handlelength=1.8)
    fig.tight_layout(pad=0.4, h_pad=0.8)
    fig.savefig(out + ".pdf"); fig.savefig(out + ".png", dpi=150)
print("wrote", out)
