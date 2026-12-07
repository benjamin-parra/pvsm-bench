#!/usr/bin/env python3
"""make_figures.py — final vector figures from cells.csv (run stats.py first).

    python3 results/make_figures.py      # -> results/figures_final/*.pdf (+ .png previews)

Every bar/point: median, 95 % hierarchical-bootstrap CI over processes (stats.py); small dash = minimum (descriptive).
A cell with a failed launch is drawn as "inf" and never as a number (pre-registration §3).
"""
import csv, os, collections
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures_final"); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "grid.linewidth": .4, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "figure.dpi": 150, "savefig.bbox": "tight", "legend.frameon": False, "legend.fontsize": 7})
# Okabe-Ito; identity is never colour alone (marker per algorithm)
STY = {"pvsm": ("#0072B2", "o"), "ips4o": ("#D55E00", "^"), "xss_omp": ("#009E73", "D"), "gnu_parallel": ("#E69F00", "v"),
       "tbb": ("#CC79A7", "P"), "std_par": ("#56B4E9", "s"), "parlay": ("#F0E442", "X"), "boost_bis": ("#999999", "<"),
       "origami": ("#000000", "*"), "vqsort": ("#117733", "h")}
LAB = {"pvsm": "PVSM", "ips4o": "IPS4o", "xss_omp": "x86-simd-sort (OpenMP)", "gnu_parallel": "GNU parallel mode",
       "tbb": "oneTBB", "std_par": "std::sort par_unseq", "parlay": "ParlayLib", "boost_bis": "Boost block_indirect"}
C = {}
for r in csv.DictReader(open(os.path.join(HERE, "cells.csv"))):
    C[(r["campaign"], r["tier"], r["algo"], r["type"], r["dist"], int(r["n"]), int(r["threads"]))] = r
X, A, W = "m8azn-metal-main", "c9g-main", "m8a16x-win-W1"
f = lambda r, k: float(r[k]) if r and r.get(k) not in (None, "") else None


def get(camp, tier, algo, t, d, n, th):
    return C.get((camp, tier, algo, t, d, n, th))


def endpoint(camp, tier, algo, t, d, n, th):
    """Cell of an endpoint figure. IPS4o is the reused-sorter run of the later sessions (primary comparison)."""
    if algo != "ips4o":
        return get(camp, tier, algo, t, d, n, th)
    rc, rt = ("m8azn-metal-reuse", "x86_R1_M") if camp == X else ("c9g-reuse", "arm_R1_M")
    return C[(rc, rt, "ips4o_reuse", t, d, n, th)]


def bar(ax, x, r, color, width, hatch=None, label=None):
    if r is None:
        return
    if r["status"] != "ok":
        ax.text(x, ax.get_ylim()[1] * .02, "∞", ha="center", va="bottom", color=color, fontsize=9); return
    m, lo, hi, mn = f(r, "median"), f(r, "q25"), f(r, "q75"), f(r, "min")   # whiskers: quartiles of the repetitions (the 95% CI of the median is in the tables)
    ax.bar(x, m, width, color=color, hatch=hatch, edgecolor="white", linewidth=.4, label=label)
    ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="k", lw=.7, capsize=1.5)
    ax.plot([x - width / 3, x + width / 3], [mn, mn], color="k", lw=.9)


def toplegend(fig, ax, ncol=3):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=ncol, bbox_to_anchor=(0.5, 1.0))


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".pdf")); fig.savefig(os.path.join(OUT, name + ".png")); plt.close(fig)


def _vl(v):
    return f"{v:.0f}" if v >= 10 else f"{v:.1f}" if v >= 1 else f"{v:.2g}"


def annotate_pts(ax, groups, fs=4.6, fmt=None, only=None):
    """Value label on every point of the line charts whose series are clearly separated (groups: [(x, y, colour)]).
    At each x the highest series is labelled above, the lowest below and the ones between to the right."""
    for x in sorted({float(xi) for gx, _, _ in groups for xi in gx}):
        if only is not None and x not in only: continue
        pts = sorted((float(yi), col) for gx, gy, col in groups for xi, yi in zip(gx, gy) if float(xi) == x and yi == yi and yi > 0)
        for rank, (yi, col) in enumerate(pts):
            if len(pts) == 1 or rank == len(pts) - 1: off, ha, va = (0, 3.6), "center", "bottom"
            elif rank == 0: off, ha, va = (0, -3.6), "center", "top"
            else: off, ha, va = (4.2, 0), "left", "center"
            ax.annotate((fmt or _vl)(yi) if fmt is None else fmt.format(yi), (x, yi), textcoords="offset points", xytext=off, ha=ha, va=va, fontsize=fs, color=col, annotation_clip=False)


def annotate_sides(ax, groups, fs=5.0):
    """Value label left of the first point and right of the last point of each series, stacked so that labels never overlap."""
    k = 72.0 / ax.figure.dpi
    for side in (0, -1):
        items = []
        for gx, gy, col in groups:
            gx, gy = list(gx), list(gy)
            if gx:
                i = 0 if side == 0 else len(gx) - 1
                items.append((ax.transData.transform((float(gx[i]), float(gy[i])))[1] * k, float(gy[i]), float(gx[i]), col))
        items.sort()
        pos = []
        for y, *_ in items: pos.append(y if not pos else max(y, pos[-1] + fs * 1.25))
        shift = (sum(y for y, *_ in items) - sum(pos)) / len(items) if items else 0
        for (y, v, x, col), q in zip(items, pos):
            ax.annotate(_vl(v), (x, v), textcoords="offset points", xytext=(-3.5 if side == 0 else 3.5, q + shift - y),
                        ha="right" if side == 0 else "left", va="center", fontsize=fs, color=col, annotation_clip=False)


def annotate_cols(ax, groups, fs=5.0, bold=lambda x: False):
    """Value label to the right of every point; at each x the labels are stacked so that they never overlap; bold(x) marks a column."""
    k = 72.0 / ax.figure.dpi
    for x in sorted({float(xi) for gx, _, _ in groups for xi in gx}):
        items = sorted((ax.transData.transform((x, float(yi)))[1] * k, float(yi), col) for gx, gy, col in groups for xi, yi in zip(gx, gy) if float(xi) == x)
        pos = []
        for y, *_ in items: pos.append(y if not pos else max(y, pos[-1] + fs * 1.2))
        shift = (sum(y for y, *_ in items) - sum(pos)) / len(items) if items else 0
        for (y, v, col), q in zip(items, pos):
            ax.annotate(_vl(v), (x, v), textcoords="offset points", xytext=(3.5, q + shift - y), ha="left", va="center", fontsize=fs, color=col,
                        fontweight="bold" if bold(x) else "normal", annotation_clip=False)


def nl(n):
    return f"2^{int(np.log2(n))}"


DISTS = ["uniform", "exponential", "almost_sorted"]; DL = ["uniform", "exponential", "almost sorted"]
NM = {"u32": 1 << 25, "f32": 1 << 25, "u64": 1 << 24, "f64": 1 << 24}   # n_M by key width
NL = {"u32": 1 << 30, "f32": 1 << 30, "u64": 1 << 29, "f64": 1 << 29}

# ---- F1: endpoint, x86, 48 threads
fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.2), sharey=False)
algos = ["pvsm", "ips4o", "xss_omp"]
for ax, t in zip(axs, ["u32", "f32", "u64", "f64"]):
    ax.set_ylim(0, max(f(endpoint(X, "T1_M", a, t, d, NM[t], 48), "ci_hi") or 0 for a in algos for d in DISTS) * 1.12)
    for i, d in enumerate(DISTS):
        for j, a in enumerate(algos):
            bar(ax, i + (j - 1) * .27, endpoint(X, "T1_M", a, t, d, NM[t], 48), STY[a][0], .25, label=LAB[a] if (t == "u32" and i == 0) else None)
    ax.set_xticks(range(3)); ax.set_xticklabels(DL, rotation=25, ha="right"); ax.set_title(f"{t}, n={nl(NM[t])}")
axs[0].set_ylabel("ns / element (48 threads)"); toplegend(fig, axs[0], 3)
save(fig, "F1_endpoint_x86")

# ---- F2: strong scaling x86 and Arm
_rc2 = plt.rc_context({"font.size": 6.8, "axes.titlesize": 6.8, "legend.fontsize": 6.3}); _rc2.__enter__()
fig, axs = plt.subplots(2, 2, figsize=(3.5, 4.0), sharex="col")
for row, (camp, tier, algs, maxT, nm) in enumerate([(X, "T2_scaling", ["pvsm", "ips4o", "xss_omp"], 48, "x86 (EPYC 9R05)"),
                                                     (A, "A3_scaling_scalable", ["pvsm", "ips4o"], 64, "Graviton5")]):
    for col, t in enumerate(["u32", "u64"]):
        ax = axs[row][col]
        ths = sorted({k[6] for k in C if k[:4] == (camp, tier, "pvsm", t)}); grp = []
        for a in algs:
            rs = [get(camp, tier, a, t, "uniform", 1 << 27, T) for T in ths]
            ok = [r is not None and r["status"] == "ok" for r in rs]
            m = np.array([f(r, "median") if o else np.nan for r, o in zip(rs, ok)])
            lo = np.array([f(r, "ci_lo") if o else np.nan for r, o in zip(rs, ok)]); hi = np.array([f(r, "ci_hi") if o else np.nan for r, o in zip(rs, ok)])
            c, mk = STY[a]
            gaps = not all(ok)    # not measured at every thread count: markers + dashed line through the measured points only
            ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=c, marker=mk, ms=3.5, lw=1, capsize=1.5, label=LAB[a], ls="none" if gaps else "-"); grp.append((ths, m, c))
            if gaps:
                okm = np.array(ok); ax.plot(np.array(ths)[okm], m[okm], color=c, lw=.9, ls=(0, (3, 2)))
        p1 = f(get(camp, tier, "pvsm", t, "uniform", 1 << 27, ths[0]), "median")
        ax.plot(ths, [p1 * ths[0] / T for T in ths], color="k", ls=":", lw=.8, label="ideal (PVSM)")
        annotate_pts(ax, grp, fs=6.0, only={1, 4, 8, max(ths)})
        ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_title(f"{nm}, {t}", fontsize=6.8)
        if col == 0: ax.set_ylabel("ns / element")
        if row == 1: ax.set_xlabel("threads")
toplegend(fig, axs[0][0], 2)
save(fig, "F2_scaling"); _rc2.__exit__(None, None, None)

# ---- F3: n sweep x86 (T3 + T2 at 2^27 + endpoint M and L), 48 threads. Top axis: input size in bytes; dotted: total L2 / L3 of the machine (lscpu, machine.txt)
L2_TOT, L3_TOT = 48 * 2**20, 256 * 2**20      # lscpu of m8azn.metal-12xl: L2 48 MiB (48 x 1 MiB), L3 256 MiB (8 x 32 MiB)
def bytes_lab(b):
    return f"{b // 2**30} GiB" if b >= 2**30 else f"{b // 2**20} MiB"
fig, axs = plt.subplots(1, 2, figsize=(5.4, 2.55), sharey=True)
for ax, (t, ts) in zip(axs, [("u32", "u32"), ("u64", "u64")]):
    w = 4 if t == "u32" else 8; grp = []
    for a in algos:
        pts = []
        for tier, ns in [("T3_nsweep", [1 << 18, 1 << 22]), ("T2_scaling", [1 << 27]), ("T1_M", [NM[t]]), ("T1_L", [NL[t]])]:
            for n in ns:
                r = get(X, tier, a, t, "uniform", n, 48)
                if r and r["status"] == "ok": pts.append((n, f(r, "median"), f(r, "ci_lo"), f(r, "ci_hi")))
        pts.sort(); n_, m, lo, hi = map(np.array, zip(*pts)); c, mk = STY[a]
        ax.errorbar(n_, m, yerr=[m - lo, hi - m], color=c, marker=mk, ms=3.5, lw=1, capsize=1.5, label=LAB[a]); grp.append((n_, m, c))
    annotate_pts(ax, grp)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_xlabel("n (elements)", fontsize=7)
    nticks = [1 << 18, 1 << 22, NM[t], 1 << 27, NL[t]]
    ax.set_xticks(nticks); ax.set_xticklabels([nl(n) for n in nticks], fontsize=6); ax.minorticks_off()
    ax.set_xlim(2 ** 17.2, 2 ** (np.log2(NL[t]) + .6))
    for cap, lbl in [(L2_TOT, "L2 total"), (L3_TOT, "L3 total")]:
        ax.axvline(cap / w, color="k", ls=":", lw=.8)
        ax.text(cap / w / 1.06, .97, f"{lbl}: {bytes_lab(cap)}", transform=ax.get_xaxis_transform(), fontsize=5, va="top", ha="right", rotation=90, color="#333333")
    ax.set_yticks([.2, .3, .5, 1, 2, 3]); ax.set_yticklabels(["0.2", "0.3", "0.5", "1", "2", "3"]); ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    top = ax.secondary_xaxis("top"); top.set_xscale("log", base=2)
    top.set_xticks(nticks)
    top.set_xticklabels([bytes_lab(n * w) + ("\n$n_M$" if n == NM[t] else "\n$n_L$" if n == NL[t] else "") for n in nticks], fontsize=5.5)
    top.minorticks_off(); top.spines["top"].set_visible(True); top.tick_params(length=2, pad=1.5)
    ax.set_title(f"{t} uniform, 48 threads", fontsize=8, pad=22)
axs[0].set_ylabel("ns / element")
h_, l_ = axs[0].get_legend_handles_labels(); fig.legend(h_, l_, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 1.07))
save(fig, "F3_nsweep_x86")

# ---- F3b: size sweep with uniform (solid, filled) and normal keys (dashed, hollow), x86 above and Arm below, all cores
ALLC = dict(C)
for fn in ("cells_normal.csv", "cells_sweep.csv"):
    for r in csv.DictReader(open(os.path.join(HERE, fn))):
        ALLC[(r["campaign"], r["tier"], r["algo"], r["type"], r["dist"], int(r["n"]), int(r["threads"]))] = r
def sweep_pts(rows, a, t, dist, th):
    pts = []
    for camp, tier, ns in rows:
        for n in ns(t):
            r = ALLC.get((camp, tier, a, t, dist, n, th))
            if r and r["status"] == "ok": pts.append((n, f(r, "median"), f(r, "ci_lo"), f(r, "ci_hi")))
    return sorted(pts)
S18, S22, S27 = [1 << 18, 1 << 22], [1 << 27], None
PLAT = [("Zen 5, 48 threads", 48, ["pvsm", "ips4o", "xss_omp"],
         [("m8azn-metal-main", "T3_nsweep", lambda t: [1 << 18, 1 << 22]), ("m8azn-metal-main", "T2_scaling", lambda t: [1 << 27]),
          ("m8azn-metal-main", "T1_M", lambda t: [NM[t]]), ("m8azn-metal-main", "T1_L", lambda t: [NL[t]])],
         [("m8azn-normal-sweep", "N2_normal_sweep", lambda t: [1 << 18, 1 << 22, 1 << 27]), ("m8azn-metal-normal", "N1_normal_M", lambda t: [NM[t]]),
          ("m8azn-metal-normal", "N1_normal_L", lambda t: [NL[t]])]),
        ("Graviton5, 64 threads", 64, ["pvsm", "ips4o"],
         [("c9g-nsweep", "A6_arm_nsweep", lambda t: [1 << 18, 1 << 22]), ("c9g-main", "A3_scaling_scalable", lambda t: [1 << 27]),
          ("c9g-main", "A1_endpoint_scalable", lambda t: [NM[t]]), ("c9g-main", "A4_L_scalable", lambda t: [NL[t]])],
         [("c9g-normal-sweep", "NA2_normal_sweep", lambda t: [1 << 18, 1 << 22, 1 << 27]), ("c9g-normal", "NA1_normal_M", lambda t: [NM[t]]),
          ("c9g-normal-sweep", "NA2_normal_L", lambda t: [NL[t]])])]
from matplotlib.lines import Line2D as _L2D
def runs(ax, pts, ticks, **kw):
    # one errorbar line per run of consecutive sizes: a size that failed leaves a gap instead of a line through it
    idx = {n: i for i, n in enumerate(ticks)}; cur = []
    for q in pts + [None]:
        if q is not None and (not cur or idx[q[0]] == idx[cur[-1][0]] + 1): cur.append(q); continue
        if cur:
            n_, m, lo, hi = map(np.array, zip(*cur)); ax.errorbar(n_, m, yerr=[m - lo, hi - m], **kw)
        cur = [q] if q is not None else []
with plt.rc_context({"font.size": 7, "axes.titlesize": 7.5, "legend.fontsize": 6.5}):
    fig, axs = plt.subplots(2, 2, figsize=(7.0, 3.9), sharey="row")
    dev = []
    for ri, (ptitle, th, algs, urows, nrows) in enumerate(PLAT):
        for ci, t in enumerate(["u32", "u64"]):
            ax = axs[ri][ci]; grp = []
            for a in algs:
                c, mk = STY[a]; tk = [1 << 18, 1 << 22, NM[t], 1 << 27, NL[t]]
                u = sweep_pts(urows, a, t, "uniform", th); nn = sweep_pts(nrows, a, t, "normal", th)
                if u:
                    runs(ax, u, tk, color=c, marker=mk, ms=3.4, lw=1, capsize=1.2, elinewidth=.6); grp.append(([x[0] for x in u], [x[1] for x in u], c))
                if nn:
                    runs(ax, nn, tk, color=c, marker=mk, mfc="white", mec=c, ms=3.4, lw=.9, ls=(0, (3, 2)), capsize=1.2, elinewidth=.5)
                    um = {x[0]: x[1] for x in u}
                    dev += [(ptitle, t, a, int(np.log2(x[0])), x[1] / um[x[0]] - 1) for x in nn if x[0] in um]
            annotate_pts(ax, grp, fs=5.0)
            ax.set_xscale("log", base=2); ax.set_yscale("log")
            ticks = [1 << 18, 1 << 22, NM[t], 1 << 27, NL[t]]
            ax.set_xticks(ticks); ax.set_xticklabels([nl(n) for n in ticks], fontsize=6.3); ax.minorticks_off()
            ax.set_xlim(2 ** 17.2, 2 ** (np.log2(NL[t]) + .6)); ax.set_title(f"{ptitle}, {t}")
            if ri == 0:
                for cap, lbl in [(L2_TOT, "L2 total"), (L3_TOT, "L3 total")]:
                    w = 4 if t == "u32" else 8
                    ax.axvline(cap / w, color="k", ls=":", lw=.7)
                    ax.text(cap / w / 1.06, .97, f"{lbl}: {bytes_lab(cap)}", transform=ax.get_xaxis_transform(), fontsize=5, va="top", ha="right", rotation=90, color="#333333")
            if ci == 0: ax.set_ylabel("ns / element")
            if ri == 1: ax.set_xlabel("n (elements)")
    hs = [_L2D([], [], color=STY[a][0], marker=STY[a][1], ms=3.4, lw=1) for a in ["pvsm", "ips4o", "xss_omp"]]
    hs += [_L2D([], [], color="k", lw=1), _L2D([], [], color="k", lw=.9, ls=(0, (3, 2)), marker="o", mfc="white", ms=3.4)]
    fig.legend(hs, ["PVSM", "IPS4o", "x86-simd-sort (OpenMP, Zen 5 only)", "uniform", "normal"], loc="lower center", ncol=5, bbox_to_anchor=(0.5, 0.995), columnspacing=1.2, handlelength=1.8)
    fig.tight_layout(pad=0.4, h_pad=0.8)
    save(fig, "F3_nsweep_both")
worst = max(dev, key=lambda d: abs(d[4]))
print("F3_nsweep_both: normal/uniform points", len(dev), "max |dev| %.1f%%" % (100 * abs(worst[4])), worst[:4], "median |dev| %.1f%%" % (100 * np.median([abs(d[4]) for d in dev])))
for d in sorted(dev, key=lambda d: -abs(d[4]))[:6]: print("   ", d[0], d[1], d[2], "2^%d" % d[3], "%+.1f%%" % (100 * d[4]))

# ---- F4: package energy per key (idle included), x86. Top: threads (n = 2^27, uniform). Bottom: size (uniform and normal, 48 threads).
# IPS4o is the default call in every point: the normal and scaling sessions did not measure the reused sorter.
with plt.rc_context({"font.size": 7, "axes.titlesize": 7.5, "legend.fontsize": 6.3}):
    fig, axs = plt.subplots(2, 2, figsize=(3.5, 4.0), sharey="row")
    algs = ["pvsm", "ips4o", "xss_omp"]; urows, nrows = PLAT[0][3], PLAT[0][4]
    def epts(rows, a, t, dist, sizes):
        out = []
        for camp, tier, ns in rows:
            for n in ns(t):
                r = ALLC.get((camp, tier, a, t, dist, n, 48))
                if r and n in sizes and r["status"] == "ok": out.append((n, f(r, "energy_nj_per_elem")))
        return sorted(out)
    for ci, t in enumerate(["u32", "u64"]):
        ax = axs[0][ci]; grp = []
        for a in algs:
            c, mk = STY[a]
            pts = [(h, f(ALLC.get((X, "T2_scaling", a, t, "uniform", 1 << 27, h)), "energy_nj_per_elem")) for h in [1, 2, 4, 8, 16, 32, 48]]
            pts = [p for p in pts if p[1] is not None]
            ax.plot(*zip(*pts), color=c, marker=mk, ms=3, lw=1); grp.append(([p[0] for p in pts], [p[1] for p in pts], c))
        ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_ylim(35, 2400); ax.set_xlim(.7, 75)
        ax.set_xticks([1, 2, 4, 8, 16, 32, 48]); ax.set_xticklabels([1, 2, 4, 8, 16, 32, 48], fontsize=6.2); ax.minorticks_off()
        ax.set_yticks([50, 100, 200, 500, 1000]); ax.set_yticklabels([50, 100, 200, 500, 1000])
        ax.set_title(f"{t}, n=$2^{{27}}$"); ax.set_xlabel("threads", labelpad=1)
        annotate_pts(ax, grp, fs=6.2, only={1, 4, 16, 48})
        ax = axs[1][ci]; grp = []; sizes = [NM[t], 1 << 27, NL[t]]
        for a in algs:
            c, mk = STY[a]
            u = epts(urows, a, t, "uniform", sizes); nn = epts(nrows, a, t, "normal", sizes)
            ax.plot(*zip(*u), color=c, marker=mk, ms=3, lw=1); grp.append(([p[0] for p in u], [p[1] for p in u], c))
            ax.plot(*zip(*nn), color=c, marker=mk, ms=3, lw=.9, ls=(0, (3, 2)), mfc="white")
            print("F4", t, a, "uniform", [round(p[1], 1) for p in u], "normal", [round(p[1], 1) for p in nn])
        ax.set_xscale("log", base=2); ax.set_xticks(sizes); ax.set_xticklabels([f"$2^{{{int(np.log2(n))}}}$" for n in sizes]); ax.minorticks_off()
        ax.set_xlim(NM[t] / 1.6, NL[t] * 1.6); ax.set_ylim(0, 255); ax.set_title(f"{t}, 48 threads"); ax.set_xlabel("n (elements)", labelpad=1)
        for (gx, gy, c), a in zip(grp, algs):
            for x, y in zip(gx, gy):
                up = a == "ips4o"
                ax.annotate(_vl(y), (x, y), textcoords="offset points", xytext=(0, 3.6 if up else -3.6), ha="center", va="bottom" if up else "top", fontsize=5.8, color=c)
    axs[0][0].set_ylabel("package energy, nJ / element"); axs[1][0].set_ylabel("package energy, nJ / element")
    hs = [_L2D([], [], color=STY[a][0], marker=STY[a][1], ms=3, lw=1) for a in algs]
    hs += [_L2D([], [], color="k", lw=1), _L2D([], [], color="k", lw=.9, ls=(0, (3, 2)), marker="o", mfc="white", ms=3)]
    lb = ["PVSM", "IPS4o", "x86-simd-sort", "uniform", "normal"]; o = [0, 3, 1, 4, 2]
    fig.legend([hs[i] for i in o], [lb[i] for i in o], loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.995), columnspacing=1.0, handlelength=1.8)
    fig.tight_layout(pad=0.3, h_pad=0.6, w_pad=0.6)
    save(fig, "F4_energy_x86")

# ---- F5: phases (raw phase_ns), x86, 48 threads, uniform. Bars plus a table with the cost of every phase.
# u32 2^25, 2^27, 2^30 and u64 2^24, 2^27 come from T8_phases; u64 2^29 (n_L) was not in T8 and comes from the re-sort experiment's baseline
# (R2_resort_L, pvsm_phases, same instance and day; its u32 2^30 row agrees with T8 within 5 %).
names = ["block sort", "pivots", "partition", "offsets", "merge"]; cols = ["#0072B2", "#E69F00", "#009E73", os.environ.get("PHASE_C4", "#CC79A7"), "#D55E00"]
rows = collections.defaultdict(list)
for fn, algo_ in (("2026-11-02_aws-m8azn-metal-s3/T8_phases.csv", None), ("2026-11-02_aws-m8azn-metal-resort/R2_resort_L.csv", "pvsm_phases")):
    for r in csv.DictReader(open(os.path.join(HERE, fn))):
        if r["phase_ns"] and r["threads"] == "48" and r["dist"] == "uniform" and (algo_ is None or r["algo"] == algo_) and not (algo_ and r["type"] == "u32"):
            rows[(r["type"], int(r["n"]))].append([int(v) / int(r["n"]) for v in r["phase_ns"].split(";")])
keys = sorted(rows, key=lambda k: (k[0], k[1]))
med = np.array([[np.median([x[p] for x in rows[k]]) for k in keys] for p in range(5)])
with plt.rc_context({"font.size": 6.5}):
    fig, ax = plt.subplots(figsize=(3.5, 2.5)); bot = np.zeros(len(keys)); bw = .56
    for p, c in enumerate(cols):
        ax.bar(range(len(keys)), med[p], bw, bottom=bot, color=c, edgecolor="white", linewidth=.4, label=names[p])
        if p in (0, 4):                                              # the two heavy phases: value inside the segment
            for x in range(len(keys)): ax.text(x, bot[x] + med[p][x] / 2, f"{med[p][x]:.3f}", ha="center", va="center", fontsize=5.2, color="white", fontweight="bold")
        bot += med[p]
    for x, tot in enumerate(bot): ax.text(x, tot, f"{tot:.3f}", ha="center", va="bottom", fontsize=5.2)
    # the three small phases: value to the right of the bar, stacked so that the labels never overlap, in the colour of the phase
    kpt = 72.0 / fig.dpi
    for x in range(len(keys)):
        base = med[0][x]; pos = []
        for p in (1, 2, 3):
            mid = base + med[p][x] / 2; base += med[p][x]
            y = ax.transData.transform((x, mid))[1] * kpt; pos.append((y, p, mid))
        ys = []
        for y, p, mid in pos: ys.append(y if not ys else max(y, ys[-1] + 5.0))
        sh = (sum(y for y, _, _ in pos) - sum(ys)) / 3
        for (y, p, mid), q in zip(pos, ys):
            v = med[p][x]; ax.annotate("<.001" if v < 5e-4 else f"{v:.3f}", (x + bw / 2, mid), textcoords="offset points", xytext=(1.5, q + sh - y), ha="left", va="center", fontsize=4.4, color={1: "#b07c00", 3: os.environ.get("PHASE_L4", "#A64D83")}.get(p, cols[p]), annotation_clip=False)
    ax.set_xlim(-.5, len(keys) - .1); ax.set_ylim(0, bot.max() * 1.2)
    ax.set_xticks(range(len(keys))); ax.set_xticklabels([f"{t}\n$2^{{{int(np.log2(n))}}}$" for t, n in keys]); ax.set_ylabel("ns / element (48 threads)")
    ax.legend(ncol=3, loc="upper left", fontsize=5.6, columnspacing=.8, handlelength=1.1)
    fig.tight_layout(pad=.3)
    save(fig, "F5_phases_x86" + os.environ.get("PHASE_SUF", ""))

# ---- F5b: phases against threads (n = 2^27, uniform): wall time and aggregate core time (phase x T)
pt = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(HERE, "2026-11-02_aws-m8azn-metal-s3", "T8_phases.csv"))):
    if r["phase_ns"] and r["dist"] == "uniform" and int(r["n"]) == 1 << 27:
        pt[(r["type"], int(r["threads"]))].append([int(v) / int(r["n"]) for v in r["phase_ns"].split(";")])
fig, axs = plt.subplots(2, 2, figsize=(5.4, 4.2), sharex="col")
for col, t in enumerate(["u32", "u64"]):
    ths = sorted(T for (tt, T) in pt if tt == t)
    for row, scale in enumerate([lambda T: 1.0, lambda T: T]):
        ax = axs[row][col]; bot = np.zeros(len(ths))
        for p_, (nm_, c) in enumerate(zip(names, cols)):
            v = np.array([np.median([x[p_] for x in pt[(t, T)]]) * scale(T) for T in ths])
            ax.bar(range(len(ths)), v, bottom=bot, color=c, edgecolor="white", linewidth=.4, label=nm_); bot += v
        ax.set_xticks(range(len(ths))); ax.set_xticklabels(ths)
        ax.set_title(f"{t}, n=2^27, uniform" + ("" if row == 0 else " (core time)"))
        ax.set_ylabel("ns / element" if row == 0 else "core-ns / element")
        if row == 1: ax.set_xlabel("threads")
toplegend(fig, axs[0][0], 5)
save(fig, "F5b_phases_vs_threads_x86")

# ---- F6: references, 48 threads, uniform, n sweep (2 x 2 at the final column width so that the point labels are legible)
refs = [("pvsm", "T7a_refs_bound", X.replace("main", "refs")), ("ips4o", "T7a_refs_bound", X.replace("main", "refs")),
        ("gnu_parallel", "T7a_refs_bound", X.replace("main", "refs")), ("tbb", "T7c_refs_unbound", X.replace("main", "refs2")),
        ("std_par", "T7c_refs_unbound", X.replace("main", "refs2")), ("parlay", "T7c_refs_unbound", X.replace("main", "refs2")),
        ("boost_bis", "T7c_refs_unbound", X.replace("main", "refs2"))]
DARK = {"#F0E442": "#8A8200", "#56B4E9": "#1F78A8", "#E69F00": "#A86F00", "#999999": "#555555", "#CC79A7": "#A04F80"}
with plt.rc_context({"font.size": 6.5, "axes.titlesize": 6.5, "legend.fontsize": 5.8}):
    fig, axs = plt.subplots(2, 2, figsize=(3.45, 3.9), sharey=True)
    for ax, t in zip(axs.flat, ["u32", "u64", "f32", "f64"]):
        grp = []; allx = []
        for a, tier, camp in refs:
            pts = []
            for cc, tt in [(camp, tier), (X.replace("main", "s3"), "T7d_refs_float_bound"), (X.replace("main", "s3"), "T7e_refs_float_unbound"), (X, "T1_M"), (X, "T1_L")]:
                for k, r in C.items():
                    if k[:4] == (cc, tt, a, t) and k[4] == "uniform" and k[6] == 48 and r["status"] == "ok": pts.append((k[5], f(r, "median"), f(r, "ci_lo"), f(r, "ci_hi")))
            pts = sorted(set(pts))
            if not pts: continue
            n_, m, lo, hi = map(np.array, zip(*pts)); c, mk = STY[a]
            ax.errorbar(n_, m, yerr=[m - lo, hi - m], color=c, marker=mk, ms=2.6, lw=.8, elinewidth=.5, capsize=.8, label=LAB[a]); grp.append((n_, m, DARK.get(c, c))); allx += list(n_)
        ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_title(f"{t} uniform")
        ax.set_xlim(min(allx) / 2 ** 1.6, max(allx) * 2 ** 1.6); ax.set_xticks([min(allx), max(allx)]); ax.set_xticklabels([nl(min(allx)), nl(max(allx))])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        annotate_sides(ax, grp, fs=5.0)
    for ax in axs[1]: ax.set_xlabel("n")
    for ax in axs[:, 0]: ax.set_ylabel("ns / element (48 threads)")
    h_, l_ = axs[0][0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.995), handlelength=1.4, columnspacing=1.0)
    fig.tight_layout(pad=0.4)
    save(fig, "F6_references_x86")

# ---- F7: Arm endpoint, scalable vs fixed 128, 64 threads
fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.2))
cfg = [("pvsm", "A1_endpoint_scalable", "PVSM scalable", "#0072B2", None), ("pvsm", "A1_endpoint_fixed128", "PVSM fixed 128-bit", "#56B4E9", "//"),
       ("ips4o", "A1_endpoint_scalable", "IPS4o", "#D55E00", None)]
for ax, t in zip(axs, ["u32", "f32", "u64", "f64"]):
    ax.set_ylim(0, max(f(endpoint(A, tr, a, t, d, NM[t], 64), "ci_hi") or 0 for a, tr, *_ in cfg for d in DISTS) * 1.12)
    for i, d in enumerate(DISTS):
        for j, (a, tr, lb, c, h) in enumerate(cfg):
            bar(ax, i + (j - 1) * .27, endpoint(A, tr, a, t, d, NM[t], 64), c, .25, hatch=h, label=lb if (t == "u32" and i == 0) else None)
    ax.set_xticks(range(3)); ax.set_xticklabels(DL, rotation=25, ha="right"); ax.set_title(f"{t}, n={nl(NM[t])}")
axs[0].set_ylabel("ns / element (64 threads)"); toplegend(fig, axs[0], 3)
save(fig, "F7_arm_endpoint")

# ---- F8: Windows, PVSM vs Origami
_rc8 = plt.rc_context({"font.size": 7, "axes.titlesize": 7.2, "legend.fontsize": 6.8}); _rc8.__enter__()
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.5), sharey=False)
for ax, n in zip(axs, [1 << 26, 1 << 30]):
    grp = []
    for a, lb, c, mk, ls in [("pvsm", "PVSM", STY["pvsm"][0], "o", "-"), ("origami_k4", "Origami k=4", "#000000", "*", ":"), ("origami_k16", "Origami k=16", "#555555", "*", "--")]:
        ths = sorted({k[6] for k in C if k[:3] == (W, "W1", a) and k[5] == n})
        rs = [get(W, "W1", a, "u32", "uniform", n, T) for T in ths]
        m = np.array([f(r, "median") for r in rs]); lo = np.array([f(r, "ci_lo") for r in rs]); hi = np.array([f(r, "ci_hi") for r in rs])
        ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=c, marker=mk, ms=4, lw=1, ls=ls, capsize=1.5, label=lb); grp.append((ths, m, c))
    annotate_pts(ax, grp, fs=5.8, only={1, 4, 16, 32})
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_xlabel("threads"); ax.set_title(f"Windows (Zen 5), u32 uniform, n={nl(n)}"); ax.set_ylim(0.15, 16)
axs[0].set_ylabel("ns / element"); toplegend(fig, axs[0], 3)
save(fig, "F8_origami_windows"); _rc8.__exit__(None, None, None)
# ---- F9: K-way merge, one thread: VMM::merge against copy + VQSort (re_sort_vqsort). Cell = 100*(t_resort/t_VMM - 1), in %.
#      Above 0 VMM is faster, below 0 re-sorting is faster. libstdc++ multiway (gnu_multiway) is never the fastest of the three in any cell, so it is not drawn.
#      Black dots = (n/B, B) pairs PVSM actually merges (auto B, all threads), drawn at the right edge of the cell at their true y.
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
mm = collections.defaultdict(dict)
for k, r in C.items():
    if k[1] == "M1_winner_map" and r["status"] == "ok":
        mm[(k[0], k[3])][(k[5], int(k[4][1:]), k[2])] = f(r, "median")
OPS = {("m8azn-merge", "u32"): [(1 << 25, 128), (1 << 27, 128), (1 << 28, 128), (1 << 29, 256), (1 << 30, 256)],
       ("m8azn-merge", "u64"): [(1 << 24, 128), (1 << 27, 128), (1 << 29, 256)],
       ("c9g-merge", "u32"): [(1 << 25, 64), (1 << 27, 256), (1 << 30, 256)],
       ("c9g-merge", "u64"): [(1 << 24, 64), (1 << 27, 256), (1 << 29, 256)]}
CLIP = 100.0
CMAP = LinearSegmentedColormap.from_list("div", ["#E8825A", "#F7F7F7", "#5B9BD5"])
NORM = Normalize(-CLIP, CLIP, clip=True)
F9_STATS = {}
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.4), sharex=True, sharey=True)
for ax, (camp, t, ttl) in zip(axs.flat, [("m8azn-merge", "u32", "x86 (EPYC 9R05) u32"), ("m8azn-merge", "u64", "x86 (EPYC 9R05) u64"),
                                         ("c9g-merge", "u32", "Graviton5 u32"), ("c9g-merge", "u64", "Graviton5 u64")]):
    d = mm[(camp, t)]; vals = {}
    for n in sorted({k[0] for k in d}):
        for K in sorted({k[1] for k in d}):
            v = {a: d.get((n, K, a)) for a in ("vmm", "gnu_multiway", "re_sort_vqsort")}
            if None in v.values(): continue
            pct = 100 * (v["re_sort_vqsort"] / v["vmm"] - 1); vals[(n, K)] = pct
            x, y = np.log2(K), np.log2(n)
            ax.add_patch(Rectangle((x - .5, y - 1), 1, 2, color=CMAP(NORM(pct)), lw=0))
            ax.text(x - .06, y, "0" if round(pct) == 0 else f"{pct:+.0f}", ha="center", va="center", fontsize=5.5, color="black")
    pts = OPS[(camp, t)]
    ax.plot([np.log2(B) + .36 for N, B in pts], [np.log2(N // B) for N, B in pts], "o", color="black", ms=3, mec="white", mew=.4, clip_on=False)
    F9_STATS[(camp, t)] = (min(vals.values()), max(vals.values()), [(N, B, vals.get((N // B, B))) for N, B in pts])
    ax.set_xlim(.5, 9.5); ax.set_ylim(15, 27); ax.set_title(ttl); ax.grid(False)
    ax.set_xticks(range(1, 10)); ax.set_xticklabels([str(2 ** i) for i in range(1, 10)], fontsize=6)
    ax.set_yticks(range(16, 27, 2)); ax.set_yticklabels([f"2^{i}" for i in range(16, 27, 2)], fontsize=6)
for ax in axs[1]: ax.set_xlabel("K (runs)")
for ax in axs[:, 0]: ax.set_ylabel("total elements merged")
from matplotlib.lines import Line2D
cb = fig.colorbar(ScalarMappable(NORM, CMAP), ax=axs, shrink=.8, pad=.02, aspect=30, extend="max", ticks=[-100, -50, 0, 50, 100])
cb.set_label("re-sort time relative to VMM (%): above 0, VMM is faster; below 0, re-sorting is faster\n(colour clipped at +100 %; numbers are exact)", fontsize=6.5)
cb.ax.tick_params(labelsize=6)
fig.legend([Line2D([], [], marker="o", color="black", mec="white", mew=.4, ms=4, ls="")], ["(n/B, B) pairs PVSM merges (dot at cell's right edge)"],
           loc="lower center", ncol=1, bbox_to_anchor=(0.45, 1.0))
save(fig, "F9_merge_winner_map")
for k, v in F9_STATS.items(): print("F9", k, "range %.1f..%.1f" % v[:2], "ops", [(N, B, None if p is None else round(p, 1)) for N, B, p in v[2]])

# ---- F10: merge kernels against K at n = 2^20 (all kernels of the earlier study)
KER = [("vmm", "VMM::merge"), ("gnu_multiway", "libstdc++ multiway"), ("tournament", "priority queue"), ("pairwise", "pairwise std::merge"),
       ("re_sort_vqsort", "copy + VQSort"), ("re_sort_timsort", "copy + timsort"), ("concat_copy", "copy only (floor)")]
KC = {"vmm": "#0072B2", "gnu_multiway": "#E69F00", "tournament": "#009E73", "pairwise": "#56B4E9", "re_sort_vqsort": "#CC79A7", "re_sort_timsort": "#D55E00", "concat_copy": "#999999"}
KM = dict(zip([k for k, _ in KER], ["o", "v", "s", "^", "D", "P", "x"]))
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.0), sharex=True)
for ax, (camp, t, ttl) in zip(axs.flat, [("m8azn-merge", "u32", "x86 u32"), ("m8azn-merge", "u64", "x86 u64"), ("c9g-merge", "u32", "Graviton5 u32"), ("c9g-merge", "u64", "Graviton5 u64")]):
    for a, lb in KER:
        ks = sorted(int(k[4][1:]) for k in C if k[:4] == (camp, "M2_kernels", a, t) and k[5] == 1 << 20)
        rs = [get(camp, "M2_kernels", a, t, f"K{K}", 1 << 20, 1) for K in ks]
        m = np.array([f(r, "median") for r in rs]); lo = np.array([f(r, "ci_lo") for r in rs]); hi = np.array([f(r, "ci_hi") for r in rs])
        ax.errorbar(ks, m, yerr=[m - lo, hi - m], color=KC[a], marker=KM[a], ms=3, lw=1, capsize=1, label=lb)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_title(ttl + ", n=2^20, one thread")
for ax in axs[1]: ax.set_xlabel("K (runs)")
for ax in axs[:, 0]: ax.set_ylabel("ns / element")
toplegend(fig, axs[0][0], 4)
save(fig, "F10_merge_kernels")

# ---- F11: PVSM with the merge phase replaced by copy + VQSort (pvsm_resort) against pvsm_phases, 48/16 threads, Zen 5
RS = "m8azn-metal-resort"
cells = [("u32", "uniform", 1 << 25, 48), ("u32", "exponential", 1 << 25, 48), ("u32", "uniform", 1 << 27, 16), ("u32", "uniform", 1 << 27, 48),
         ("u32", "uniform", 1 << 28, 48), ("u32", "uniform", 1 << 30, 48), ("u64", "uniform", 1 << 24, 48), ("u64", "exponential", 1 << 24, 48),
         ("u64", "uniform", 1 << 27, 16), ("u64", "uniform", 1 << 27, 48), ("u64", "uniform", 1 << 29, 48)]
RAT = {(r["campaign"], r["tier"], r["algo"], r["type"], r["dist"], int(r["n"]), int(r["threads"])): r for r in csv.DictReader(open(os.path.join(HERE, "ratios.csv")))}
fig, ax = plt.subplots(figsize=(7.2, 2.8))
for i, (t, d, n, T) in enumerate(cells):
    tier = "R2_resort_L" if n >= 1 << 29 or (t, n) == ("u32", 1 << 30) else "R1_resort"
    q = RAT.get((RS, tier, "pvsm_resort", t, d, n, T))
    if not q: continue
    r, lo, hi = float(q["ratio_over_ref"]), float(q["ci_lo"]), float(q["ci_hi"])      # bootstrap CI of the ratio of medians (stats.py)
    ax.bar(i, r - 1, color="#CC79A7" if r > 1 else "#009E73", edgecolor="white", linewidth=.4)
    ax.errorbar(i, r - 1, yerr=[[r - lo], [hi - r]], color="k", lw=.7, capsize=1.5)
ax.axhline(0, color="k", lw=.6)
ax.set_xticks(range(len(cells))); ax.set_xticklabels([f"{t} {d[:3]}\n2^{int(np.log2(n))} T={T}" for t, d, n, T in cells], rotation=35, ha="right", fontsize=6)
ax.set_ylabel("time relative to pvsm - 1"); ax.set_yticks([-.2, 0, .2, .4, .6]); ax.set_yticklabels(["-20%", "0", "+20%", "+40%", "+60%"])
ax.set_title("PVSM with merge phase = copy + VQSort, against PVSM (above 0: slower)", fontsize=8)
save(fig, "F11_pvsm_resort_x86")

# ---- F12: kernel under contention: C copies of the merge kernel at once, each pinned to its own core (Zen 5)
import glob, re
cont = collections.defaultdict(list)
for fn in glob.glob(os.path.join(HERE, "2026-11-02_aws-m8azn-metal-resort", "contention", "c*_p*.csv")):
    m_ = re.match(r"c(\d+)_(vmm|re_sort_vqsort)_(u32|u64)_(K\d+)_(\d+)_p\d+\.csv", os.path.basename(fn))
    if not m_: continue
    Cn, a, t, K, n = m_.groups()
    for r in csv.DictReader(open(fn)): cont[(t, K, int(n), int(Cn), a)].append(float(r["ns_per_elem"]))
cfgs = [("u32", "K128", 1 << 20), ("u32", "K256", 1 << 20), ("u32", "K256", 1 << 22), ("u64", "K128", 1 << 20), ("u64", "K256", 1 << 20)]
fig, ax = plt.subplots(figsize=(4.2, 2.8))
for (t, K, n), mk in zip(cfgs, ["o", "s", "^", "D", "v"]):
    xs = [c_ for c_ in (1, 12, 24, 48) if (t, K, n, c_, "vmm") in cont]
    ys = [np.median(cont[(t, K, n, c_, "re_sort_vqsort")]) / np.median(cont[(t, K, n, c_, "vmm")]) for c_ in xs]
    ax.plot(xs, ys, marker=mk, ms=4, lw=1, label=f"{t} {K} n=2^{int(np.log2(n))}")
ax.axhline(1, color="k", lw=.6, ls=":")
ax.set_xlabel("concurrent copies of the kernel (one per core)"); ax.set_ylabel("copy+VQSort time / VMM time"); ax.set_xscale("log", base=2)
ax.set_xticks([1, 12, 24, 48]); ax.set_xticklabels(["1", "12", "24", "48"]); ax.legend(fontsize=6)
ax.set_title("below 1: copy+VQSort faster", fontsize=8)
save(fig, "F12_merge_contention")

# ---- F13: integer-key references (n_M, 48 threads): PVSM against radix / integer sorts
RX, RS2, MN = "m8azn-metal-radix", "m8azn-metal-resort", X
def refcell(algo, t, d):
    n = NM[t]
    if algo in ("pvsm", "ips4o"):
        return get(MN, "T4a_N1_M" if d == "few_unique" else "T1_M", algo, t, "few_unique" if d == "few_unique" else d, n, 48)
    if algo == "ips2ra": return get(RX, "X1_radix_M", algo, t, d, n, 48)
    return get(RS2, "R3_parlay_unpinned" if algo == "parlay_intsort" else "R4_dts_unpinned", algo, t, d, n, 48)
RA = ["pvsm", "ips4o", "ips2ra", "parlay_intsort", "dtsort"]
RC = {"pvsm": "#0072B2", "ips4o": "#D55E00", "ips2ra": "#009E73", "parlay_intsort": "#E69F00", "dtsort": "#999999"}
RL = {"pvsm": "PVSM", "ips4o": "IPS4o", "ips2ra": "IPS2Ra (radix)", "parlay_intsort": "ParlayLib integer sort", "dtsort": "DovetailSort"}
RD = ["uniform", "exponential", "almost_sorted", "few_unique"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.5))
for ax, t in zip(axs, ["u32", "u64"]):
    for i, d in enumerate(RD):
        for j, a in enumerate(RA):
            r = refcell(a, t, d)
            if r: bar(ax, i + (j - 2) * .16, r, RC[a], .15, label=RL[a] if (t == "u32" and i == 0) else None)
    ax.set_xticks(range(len(RD))); ax.set_xticklabels(["uniform", "exponential", "almost sorted", "16 unique"], rotation=20, ha="right")
    ax.set_title(f"{t}, n={nl(NM[t])}, 48 threads"); ax.set_ylim(0, 0.95 if t == "u32" else 1.1)
axs[0].set_ylabel("ns / element")
toplegend(fig, axs[0], 5)
save(fig, "F13_integer_references_x86")

# ---- F14: copy+VQSort time / VMM time against K (one thread, hot data): both regimes, all K measured (M1)
fig, axs = plt.subplots(2, 2, figsize=(7.2, 4.6), sharex=True, sharey=True)
NSEL = [(1 << 16, "#999999"), (1 << 20, "#0072B2"), (1 << 24, "#D55E00"), (1 << 26, "#009E73")]
PVSM_K = {"m8azn-merge": (128, 256), "c9g-merge": (64, 256)}
for ax, (camp, t, ttl) in zip(axs.flat, [("m8azn-merge", "u32", "x86 u32"), ("m8azn-merge", "u64", "x86 u64"), ("c9g-merge", "u32", "Graviton5 u32"), ("c9g-merge", "u64", "Graviton5 u64")]):
    for n, col in NSEL:
        ks = sorted(int(k[4][1:]) for k in C if k[:4] == (camp, "M1_winner_map", "vmm", t) and k[5] == n)
        ys, lo, hi = [], [], []
        for K in ks:
            a = get(camp, "M1_winner_map", "vmm", t, f"K{K}", n, 1); b = get(camp, "M1_winner_map", "re_sort_vqsort", t, f"K{K}", n, 1)
            ys.append(f(b, "median") / f(a, "median")); lo.append(f(b, "ci_lo") / f(a, "ci_hi")); hi.append(f(b, "ci_hi") / f(a, "ci_lo"))
        ys, lo, hi = map(np.array, (ys, lo, hi))
        ax.errorbar(ks, ys, yerr=[ys - lo, hi - ys], color=col, marker="o", ms=3, lw=1, capsize=1, label=f"n=2^{int(np.log2(n))}")
    ax.axhline(1, color="k", lw=.7, ls=":")
    ax.axhspan(0.1, 1, color="#CC79A7", alpha=.12, lw=0)
    for kk in PVSM_K[camp]: ax.axvline(kk, color="k", lw=.6, ls="--", alpha=.5)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_ylim(.3, 8); ax.set_title(ttl)
    ax.set_yticks([.5, 1, 2, 4]); ax.set_yticklabels(["0.5", "1", "2", "4"])
for ax in axs[1]: ax.set_xlabel("K (runs)")
for ax in axs[:, 0]: ax.set_ylabel("copy+VQSort time / VMM time")
axs[0][0].legend(fontsize=6, loc="upper left")
fig.text(0.5, 1.0, "shaded: copy+VQSort faster; dashed: K = B that PVSM uses", ha="center", fontsize=7)
save(fig, "F14_resort_over_vmm_vs_K")

# ---- F9_resort_vs_vmm: heat map of the merge comparison (one thread). Cell = copy+VQSort time / VMM time for K sorted runs of n keys in total.
# Orange: re-sorting is faster; blue: VMM is faster; grey frame and bold: the K that PVSM uses. The value is printed in every cell, so no label can overlap.
from matplotlib.colors import LinearSegmentedColormap as _LSC, TwoSlopeNorm as _TSN
SZ = [(1 << 18, "2^18"), (1 << 20, "2^20"), (1 << 22, "2^22"), (1 << 26, "2^26")]
cmap9 = _LSC.from_list("resort", ["#E8833A", "#F4F2EE", "#2A78D6"])
norm9 = _TSN(vcenter=0.0, vmin=-1.7, vmax=3.0)
F9R = {}
with plt.rc_context({"font.size": 6.5, "axes.titlesize": 7.5}):
    fig, axs = plt.subplots(2, 2, figsize=(6.2, 3.55))
    for pi, (ax, (camp, t, ttl)) in enumerate(zip(axs.flat, [("m8azn-merge", "u32", "Zen 5, u32"), ("m8azn-merge", "u64", "Zen 5, u64"), ("c9g-merge", "u32", "Graviton5, u32"), ("c9g-merge", "u64", "Graviton5, u64")])):
        Ks = sorted({int(k[4][1:]) for k in C if k[:4] == (camp, "M1_winner_map", "vmm", t)})
        k0, k1 = PVSM_K[camp]; lo_b, hi_b = k0 / 2 ** .5, k1 * 2 ** .5
        M = np.full((len(SZ), len(Ks)), np.nan)
        for i, (n, _) in enumerate(SZ):
            for j, K in enumerate(Ks):
                a_ = get(camp, "M1_winner_map", "vmm", t, f"K{K}", n, 1); b_ = get(camp, "M1_winner_map", "re_sort_vqsort", t, f"K{K}", n, 1)
                if a_ and b_ and f(a_, "median") and f(b_, "median"): M[i, j] = f(b_, "median") / f(a_, "median"); F9R.setdefault((camp, t, n), {})[K] = M[i, j]
        ax.imshow(np.log2(M), cmap=cmap9, norm=norm9, aspect="auto")
        for i in range(len(SZ)):
            for j, K in enumerate(Ks):
                if np.isnan(M[i, j]): continue
                inb = lo_b <= K <= hi_b
                ax.text(j, i, f"{M[i, j]:.2f}" if M[i, j] < 10 else f"{M[i, j]:.0f}", ha="center", va="center", fontsize=5.6, fontweight="bold" if inb else "normal", color="black")
        cols = [j for j, K in enumerate(Ks) if lo_b <= K <= hi_b]
        if cols: ax.add_patch(plt.Rectangle((min(cols) - .5, -.5), max(cols) - min(cols) + 1, len(SZ), fill=False, ec="#444444", lw=1.3))
        ax.set_xticks(range(len(Ks))); ax.set_xticklabels([str(K) for K in Ks], fontsize=6)
        ax.set_yticks(range(len(SZ))); ax.set_yticklabels([l for _, l in SZ], fontsize=6)
        ax.set_title(ttl, fontsize=7.5, pad=3); ax.tick_params(length=0)
        for sp in ax.spines.values(): sp.set_visible(False)
        if pi >= 2: ax.set_xlabel("K (sorted runs merged)", fontsize=6.5)
        if pi % 2 == 0: ax.set_ylabel("keys per merge", fontsize=6.5)
    fig.tight_layout(pad=0.4, h_pad=0.8, w_pad=0.6)
    sm = plt.cm.ScalarMappable(norm=norm9, cmap=cmap9)
    cb = fig.colorbar(sm, ax=axs, orientation="horizontal", fraction=0.045, pad=0.14, aspect=45)
    cb.set_ticks(np.log2([.4, .5, 1, 2, 4, 8])); cb.set_ticklabels(["0.4", "0.5", "1", "2", "4", "8"]); cb.ax.tick_params(labelsize=6, length=2)
    cb.set_label("re-sort time / VMM time   (orange: re-sort faster, blue: VMM faster; frame: K used by PVSM)", fontsize=6.3)
    cb.outline.set_visible(False)
    save(fig, "F9_resort_vs_vmm")
for (camp, t), _ in [((c, tt), 0) for c, tt in [("m8azn-merge", "u32"), ("m8azn-merge", "u64"), ("c9g-merge", "u32"), ("c9g-merge", "u64")]]:
    for n, lb in SZ:
        d = F9R[(camp, t, n)]; below = [K for K in sorted(d) if d[K] < 1]
        print("F9R", camp, t, lb[:4], " ".join(f"K{K}={d[K]:.2f}" for K in (64, 128, 256, 512)), "first<1:", below[0] if below else "never")

# ---- F15: roofline (scaling form), x86, n = 2^27. Memory floor = bytes moved per element / STREAM-copy bandwidth(T), as a BAND:
#      4*s B/elem (two passes: block phase in+out, merge phase in+out) to 6*s (cached stores add a read-for-ownership of the output pass).
#      The per-element traffic is a model, not a measurement (no DRAM counters on the instance). Compute ceiling = PVSM(T=1)/T.
bw = {int(r["threads"]): float(r["copy"]) * 1e6 for r in csv.DictReader(open(os.path.join(HERE, "2026-11-02_aws-m8azn-metal-main", "stream.csv")))}   # B/s, STREAM copy (counts r+w)
Ts = sorted(bw)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1))
rl_rows = []
for ax, (t, sz) in zip(axs, [("u32", 4), ("u64", 8)]):
    T = np.array(Ts, float)
    lo_f = 4 * sz / np.array([bw[k] for k in Ts]) * 1e9; hi_f = 6 * sz / np.array([bw[k] for k in Ts]) * 1e9
    p1 = f(get(X, "T2_scaling", "pvsm", t, "uniform", 1 << 27, 1), "median")
    ideal = p1 / T
    ax.fill_between(T, lo_f, hi_f, color="#999999", alpha=.35, lw=0, label="memory floor band (4s-6s B/elem / STREAM copy)")
    ax.plot(T, ideal, "--", color=STY["pvsm"][0], lw=1, label="compute ceiling: PVSM(T=1)/T")
    for a in ["pvsm", "ips4o", "xss_omp"]:
        ths = sorted(k[6] for k in C if k[:4] == (X, "T2_scaling", a, t) and k[5] == 1 << 27)
        rs = [get(X, "T2_scaling", a, t, "uniform", 1 << 27, k) for k in ths]
        m = np.array([f(r, "median") for r in rs]); lo = np.array([f(r, "ci_lo") for r in rs]); hi = np.array([f(r, "ci_hi") for r in rs])
        ax.errorbar(ths, m, yerr=[m - lo, hi - m], color=STY[a][0], marker=STY[a][1], ms=3.5, lw=1, capsize=1.5, label=LAB[a])
        if a == "pvsm":
            for k, mm in zip(ths, m):
                if k in bw:
                    i = Ts.index(k); rl_rows.append(dict(type=t, threads=k, pvsm_ns_per_elem=round(mm, 4), floor_4s=round(lo_f[i], 4), floor_6s=round(hi_f[i], 4),
                                                         compute_ceiling=round(ideal[i], 4), above_floor_4s=round(mm / lo_f[i], 2), above_floor_6s=round(mm / hi_f[i], 2),
                                                         stream_copy_GBs=round(bw[k] / 1e9, 1)))
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_title(f"{t}, n=2^27, uniform"); ax.set_xlabel("threads")
axs[0].set_ylabel("ns / element"); toplegend(fig, axs[0], 2)
save(fig, "F15b_scaling_form_x86")
with open(os.path.join(HERE, "roofline_scaling_data.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rl_rows[0])); w.writeheader(); w.writerows(rl_rows)

# ---- F16/F17: generations (Zen 3 / Zen 4 / Zen 5 at 32 threads, m6a / m7a / m8a 16xlarge) and Graviton5 (64 threads)
GEN = [("m6a-gen", "G1_endpoint", 32, "Zen 3 (m6a, 32 thr)", "#E69F00"), ("m7a-gen", "G1_endpoint", 32, "Zen 4 (m7a, 32 thr)", "#56B4E9"),
       ("m8a-gen", "G1_endpoint", 32, "Zen 5 (m8a, 32 thr)", "#0072B2"), ("c9g-main", "A1_endpoint_scalable", 64, "Graviton5 (c9g, 64 thr)", "#009E73")]
GC = [(t, d) for t in ["u32", "f32", "u64", "f64"] for d in ["uniform", "exponential", "almost_sorted"]]
def gen_fig(name, algo, refalgo_for, ylabel, title, ylim=None, camps=GEN):
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    for j, (camp, tier, T, lb, col) in enumerate(camps):
        for i, (t, d) in enumerate(GC):
            n = NM[t]
            q = RAT.get((camp, tier, algo, t, d, n, T))
            if not q: continue
            r, lo, hi = float(q["ratio_over_ref"]), float(q["ci_lo"]), float(q["ci_hi"])
            if q["status"] != "ok": continue
            x = i + (j - (len(camps) - 1) / 2) * .2
            ax.bar(x, r, .18, color=col, edgecolor="white", linewidth=.3, label=lb if i == 0 else None)
            ax.errorbar(x, r, yerr=[[r - lo], [hi - r]], color="k", lw=.5, capsize=1)
    ax.axhline(1, color="k", lw=.7, ls=":")
    ax.set_xticks(range(len(GC))); ax.set_xticklabels([f"{t} {d.replace('_',' ')}" for t, d in GC], rotation=35, ha="right", fontsize=6)
    ax.set_ylabel(ylabel)
    if ylim: ax.set_ylim(*ylim)
    toplegend(fig, ax, 4)
    save(fig, name)
gen_fig("F16_pvsm_vs_ips4o_generations", "ips4o", None, "IPS4o time / PVSM time (above 1: PVSM faster)", "")
GEN_R = GEN[:3] + [("c9g-resort", "A5_arm_resort", 64, "Graviton5 (c9g, 64 thr)", "#009E73")]
gen_fig("F17_pvsm_resort_generations", "pvsm_resort", None, "PVSM-resort time / PVSM time (below 1: resort faster)", "", camps=GEN_R)

print("figures:", sorted(os.listdir(OUT)))
