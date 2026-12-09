#!/usr/bin/env python3
"""make_fig_origami.py: Figure 8 of the paper (PVSM against Origami on Windows, column width).

    python3 analysis/make_fig_origami.py cells.csv out_prefix        (run it from build/flat, see run_pipeline.sh)

It reads the raw result tables, not cells.csv (the first argument is kept for the command line of the pipeline).
Lines: u32 uniform keys, campaign m8a16x-win-W1 (Origami as published, AVX-512, k = 4 and 16) and PVSM.
Hollow markers: u32 exponential keys, campaign m8a16x-win-exp512 (PVSM and Origami with the changes for repeated keys, AVX-512, k = 16).
Triangles: u32 normal keys, campaign m8a16x-win-normal2 (Origami with the changes at every thread count, PVSM only in the anchor cells).
Error bars: 95% bootstrap interval of the median over the repetitions (500 resamples, fixed seed), so the figure repeats exactly.
Numbers under each panel: ns per key, PVSM uniform/exponential, Origami k=4/k=16, and the changed Origami exponential/normal.
"""
import csv, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
out = sys.argv[2]
def load(p): return list(csv.DictReader(open(p)))
W1 = load("2026-11-02_aws-m8a16x-win-W1/W1.csv"); EX = load("2026-12-07_aws-m8a16x-win-exp512/Wexp.csv"); NO = load("2026-12-09_aws-m8a16x-win-normal2/Wnormal.csv")
rng = np.random.default_rng(1)
def series(rows, impl, dist, n, k=None):
    o = {}
    for x in rows:
        if x["impl"] != impl or x["data"].split(":")[1] != dist or int(x["n"]) != n: continue
        if k is not None and int(x["param"]) != k: continue
        o.setdefault(int(x["threads"]), []).append(float(x["ns_per_elem"]))
    ths = sorted(o); m = []; lo = []; hi = []
    for t in ths:
        v = np.array(o[t]); m.append(np.median(v))
        bs = [np.median(rng.choice(v, len(v))) for _ in range(500)]; lo.append(np.percentile(bs, 2.5)); hi.append(np.percentile(bs, 97.5))
    return ths, np.array(m), np.array(lo), np.array(hi)
BL = "#0072B2"; OR = "#D55E00"; GR = "#555555"
plt.rcParams.update({"font.size": 7, "axes.titlesize": 7.2, "legend.fontsize": 6.6})
fig, axs = plt.subplots(2, 1, figsize=(3.45, 3.12))
def fmt(v): return f"{v:.2g}" if v < 10 else f"{v:.0f}"
for ax, n in zip(axs, [1 << 26, 1 << 30]):
    spec = [("pvsm uni", W1, "pvsm", "uniform", None, BL, "o", "-", True),
            ("k4", W1, "origami", "uniform", 4, "#000000", "*", ":", True),
            ("k16", W1, "origami", "uniform", 16, GR, "*", "--", True),
            ("pvsm exp", EX, "pvsm", "exponential", None, BL, "o", "-", False),
            ("or exp", EX, "origami_fix2_512", "exponential", None, OR, "*", "-", False),
            ("pvsm nor", NO, "pvsm", "normal", None, BL, "^", "none", False),
            ("or nor", NO, "origami_fix2_512", "normal", None, OR, "^", "none", False)]
    D = {}
    for name, rows, impl, dist, k, c, mk, ls, filled in spec:
        t, m, lo, hi = series(rows, impl, dist, n, k); D[name] = (t, m)
        kw = dict(color=c, marker=mk, ms=4 if mk != "*" else 5, lw=1 if ls != "none" else 0, ls=ls if ls != "none" else "", capsize=1.2, elinewidth=.7)
        if not filled: kw.update(mfc="white", mew=1)
        if name.endswith("nor"): kw.update(mfc=c, mec="white", mew=.5, ms=4.6, lw=0, ls="")
        ax.errorbar(t, m, yerr=[m - lo, hi - m], **kw)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_ylim(0.15, 16); ax.set_ylabel("ns / element")
    ax.set_title(f"Windows (Zen 5), u32, n=2^{int(np.log2(n))}")
    ax.set_xticks([1, 2, 4, 8, 16, 32]); ax.set_xticklabels([f"2$^{i}$" for i in range(6)])
    T = [1, 2, 4, 8, 16, 32]
    def row(name, y, color, label, second):
        ax.text(-0.02, y, label, transform=ax.transAxes, ha="right", va="top", fontsize=5.6, color=color)
        for i, t in enumerate(T):
            parts = []
            for nm in (name, second):
                tt, mm = D[nm]; parts.append(fmt(mm[tt.index(t)]) if t in tt else "")
            ax.text(i / 5 * 0.88 + 0.06, y, "/".join(parts), transform=ax.transAxes, ha="center", va="top", fontsize=5.6, color=color)
    row("pvsm uni", -0.34, BL, "PVSM uni/exp", "pvsm exp")
    row("k4", -0.48, GR, "Origami k4/k16", "k16")
    row("or exp", -0.62, OR, "Origami chg. e/n", "or nor")
h = [Line2D([], [], color=BL, marker="o", ms=4, lw=1, label="PVSM"), Line2D([], [], color="#000", marker="*", ms=5, lw=1, ls=":", label="Origami k=4"),
     Line2D([], [], color=GR, marker="*", ms=5, lw=1, ls="--", label="Origami k=16"), Line2D([], [], color=OR, marker="*", ms=5, lw=1, label="Origami changed"),
     Line2D([], [], color="#444", marker="o", mfc="white", ms=4, lw=0, label="exponential keys"), Line2D([], [], color="#444", marker="^", ms=4, lw=0, label="normal keys")]
fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.0), columnspacing=1.0, handletextpad=.4)
fig.text(0.62, 0.006, "threads", ha="center", fontsize=7)
fig.subplots_adjust(left=0.23, right=0.97, top=0.81, bottom=0.215, hspace=1.12)
fig.savefig(out + ".png", dpi=160); fig.savefig(out + ".pdf")
print("wrote", out)
