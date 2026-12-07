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
    H = 3.62; fig = plt.figure(figsize=(3.45, H))
    axs = [fig.add_axes([0.215, b / H, 0.77, 0.7 / H]) for b in (2.37, 0.85)]
    store = {}
    for ax, n, t in zip(axs, (1 << 26, 1 << 30), ("n=2^26", "n=2^30")):
        for camp, algo, dist, lab, col, mk, ls in (("m8a16x-win-W1", "pvsm", "uniform", "PVSM", BLUE, "o", "-"),
                                                   ("m8a16x-win-W1", "origami_k4", "uniform", "Origami k=4", "#000000", "*", ":"),
                                                   ("m8a16x-win-W1", "origami_k16", "uniform", "Origami k=16", "#555555", "*", "--")):
            ths, m, lo, hi = series(camp, algo, dist, n)
            ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=col, marker=mk, ms=4, lw=1, ls=ls, capsize=1.5, label=lab)
            store[(algo, n)] = dict(zip(ths, m))
        for camp, algo, lab, col, mk in (("m8a16x-win-exp512", "pvsm", "PVSM exp.", BLUE, "o"), ("m8a16x-win-exp512", "origami_fix2_512_k16", "Origami changed, exp.", "#D55E00", "*")):
            ths, m, lo, hi = series(camp, algo, "exponential", n)
            ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=col, marker=mk, mfc="none", ms=5, lw=0, elinewidth=.7, capsize=1.2, label=lab)
            store[(algo + "_exp", n)] = dict(zip(ths, m))
        # every number is printed under the panel, aligned with its thread count, so that no number sits on a curve
        ax.tick_params(labelbottom=True)
        ths_all = sorted(store[("pvsm", n)])
        rows = (("PVSM uni/exp", BLUE, lambda T: "%.2g/%.2g" % (store[("pvsm", n)][T], store[("pvsm_exp", n)][T])),
                ("Origami k4/k16", "#444444", lambda T: "%.2g/%.2g" % (store[("origami_k4", n)][T], store[("origami_k16", n)][T])),
                ("Origami changed, exp", "#D55E00", lambda T: "%.2g" % store[("origami_fix2_512_k16_exp", n)][T]))
        for r_i, (lab_r, col_r, fmt) in enumerate(rows):
            dy = -24 - 8 * r_i                       # points below the axis, under the tick labels
            ax.annotate(lab_r, xy=(0, 0), xycoords="axes fraction", xytext=(-3, dy), textcoords="offset points", ha="right", va="center", fontsize=5.4, color=col_r, annotation_clip=False)
            for T in ths_all: ax.annotate(fmt(T), xy=(T, 0), xycoords=ax.get_xaxis_transform(), xytext=(0, dy), textcoords="offset points", ha="center", va="center", fontsize=5.4, color=col_r, annotation_clip=False)
        ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_ylim(0.15, 16); ax.set_xlim(0.6, 40); ax.set_ylabel("ns / element")
        ax.set_title("Windows (Zen 5), u32, " + t)
    fig.text(0.575, 0.018, "threads", ha="center", fontsize=7)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0), columnspacing=1.0, handletextpad=0.5, handlelength=1.5)
    fig.savefig(out + ".pdf", bbox_inches="tight", pad_inches=0.02); fig.savefig(out + ".png", dpi=150, bbox_inches="tight", pad_inches=0.02)
print("wrote", out)
