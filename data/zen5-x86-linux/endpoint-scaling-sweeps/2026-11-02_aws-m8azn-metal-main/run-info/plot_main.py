import csv, collections, statistics as st, random, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
D = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = D + "/figures/"
# Okabe-Ito (colour-blind safe) + marker per algo, so identity is never colour alone
STY = {"pvsm": ("#0072B2", "o"), "pvsm_res": ("#56B4E9", "s"), "ips4o": ("#D55E00", "^"),
       "xss_omp": ("#009E73", "D"), "xss_omp16": ("#117733", "v"), "pvsm_aa": ("#999999", "x"),
       "origami": ("#CC79A7", "P")}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "figure.dpi": 150, "savefig.bbox": "tight"})
def load(f):
    return list(csv.DictReader(open(f"{D}/{f}.csv")))
def cell_stats(rows, nboot=400):
    """median over all reps, 95% CI by resampling processes (each process = median of its reps), min."""
    by = collections.defaultdict(list)
    for x in rows: by[x["run_id"]].append(float(x["ns_per_elem"]))
    pm = [st.median(v) for v in by.values()]
    allv = [t for v in by.values() for t in v]
    rnd = random.Random(1); bs = []
    for _ in range(nboot):
        s = [rnd.choice(pm) for _ in pm]; bs.append(st.median(s))
    return st.median(allv), np.percentile(bs, 2.5), np.percentile(bs, 97.5), min(allv), len(pm)
def group(rows, keyf):
    g = collections.defaultdict(list)
    for x in rows: g[keyf(x)].append(x)
    return g
def key_algo(x):
    return "xss_omp16" if (x["algo"] == "xss_omp" and x["threads"] == "16") else x["algo"]

# ---- Fig 1: endpoint n_M
rows = load("T1_M"); g = group(rows, lambda x: (x["type"], x["dist"], key_algo(x)))
types = ["u32", "f32", "u64", "f64"]; dists = ["uniform", "exponential", "almost_sorted"]
algos = ["pvsm", "pvsm_res", "ips4o", "xss_omp", "xss_omp16"]
fig, axs = plt.subplots(1, 4, figsize=(11, 3.1), sharey=False)
for ax, t in zip(axs, types):
    for j, a in enumerate(algos):
        c, m = STY[a]
        for i, d in enumerate(dists):
            if (t, d, a) not in g: continue
            med, lo, hi, mn, _ = cell_stats(g[(t, d, a)])
            x = i + (j - 2) * .14
            ax.errorbar(x, med, yerr=[[med - lo], [hi - med]], fmt=m, color=c, ms=5, capsize=2, lw=1,
                        label=a if (t == "u32" and i == 0) else None)
            ax.plot(x, mn, marker="_", color=c, ms=9, mew=1.5, alpha=.8)
    ax.set_xticks(range(3)); ax.set_xticklabels(["unif", "exp", "alm.sorted"]); ax.set_title(t)
    ax.set_ylim(bottom=0)
axs[0].set_ylabel("ns / element (48 threads)")
axs[0].legend(frameon=False, fontsize=7, loc="upper left")
fig.suptitle("Fig. 1  Endpoint, n_M (2^25 for 32-bit, 2^24 for 64-bit): median ± 95% CI over processes; dash = minimum", y=1.03, fontsize=9)
fig.savefig(OUT + "fig1_endpoint.png"); plt.close(fig)

# ---- Fig 2: strong scaling n=2^27
rows = load("T2_scaling"); g = group(rows, lambda x: (x["type"], key_algo(x) if x["threads"] != "x" else x["algo"], int(x["threads"])))
fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.2))
for ax, t in zip(axs, ["u32", "u64"]):
    for a in ["pvsm", "ips4o", "xss_omp"]:
        ts = sorted({k[2] for k in g if k[0] == t and k[1] in (a, a + "16")})
        pts = []
        for T in ts:
            kk = [k for k in g if k[0] == t and k[2] == T and k[1] in (a, a + "16")]
            if kk: pts.append((T, cell_stats(g[kk[0]])))
        c, m = STY[a]
        ax.errorbar([p[0] for p in pts], [p[1][0] for p in pts],
                    yerr=[[p[1][0] - p[1][1] for p in pts], [p[1][2] - p[1][0] for p in pts]],
                    fmt="-" + m, color=c, ms=5, capsize=2, lw=1.2, label=a)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_title(f"{t}, n = 2^27")
    ax.set_xlabel("threads")
axs[0].set_ylabel("ns / element"); axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("Fig. 2  Strong scaling (median ± 95% CI)", y=1.02, fontsize=9)
fig.savefig(OUT + "fig2_scaling.png"); plt.close(fig)

# ---- Fig 3: size sweep, 48 threads, uniform (pooled from T3, T1, T2)
import math
fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.2))
src = [("T3_nsweep", None), ("T1_M", None), ("T2_scaling", None), ("T1_L", None)]
allrows = []
for f, _ in src: allrows += load(f)
for ax, t in zip(axs, ["u32", "u64"]):
    for a in ["pvsm", "ips4o", "xss_omp"]:
        sel = [x for x in allrows if x["type"] == t and x["dist"] == "uniform" and x["threads"] == "48" and x["algo"] == a]
        gg = group(sel, lambda x: int(x["n"]))
        ns = sorted(gg); pts = [cell_stats(gg[n]) for n in ns]
        c, m = STY[a]
        ax.errorbar([math.log2(n) for n in ns], [p[0] for p in pts],
                    yerr=[[p[0] - p[1] for p in pts], [p[2] - p[0] for p in pts]], fmt="-" + m, color=c, ms=5, capsize=2, lw=1.2, label=a)
    ax.set_yscale("log"); ax.set_xlabel("log2 n"); ax.set_title(f"{t}, 48 threads, uniform")
axs[0].set_ylabel("ns / element"); axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("Fig. 3  Size sweep (points from T3, T1, T2; 2^18–2^30)", y=1.02, fontsize=9)
fig.savefig(OUT + "fig3_nsweep.png"); plt.close(fig)

# ---- Fig 4: energy per element, net of idle power
idle = [float(r["uj"]) / float(r["seconds"]) / 1e6 for r in csv.DictReader(open(f"{D}/idle.csv"))]  # W
P0 = st.median(idle)
rows = load("T1_M"); sel = [x for x in rows if x["dist"] == "uniform" and x["threads"] == "48" and x["algo"] in ("pvsm", "ips4o", "xss_omp")]
fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.2))
for ax, (lab, net) in zip(axs, [("total package energy", False), (f"net of idle ({P0:.0f} W)", True)]):
    for i, t in enumerate(types):
        for j, a in enumerate(["pvsm", "ips4o", "xss_omp"]):
            v = []
            for x in sel:
                if x["type"] == t and x["algo"] == a:
                    n = int(x["n"]); e = float(x["pkg_energy_uj"]) * 1e-6
                    if net: e -= P0 * float(x["time_ns"]) * 1e-9
                    v.append(e / n * 1e9)
            c, m = STY[a]
            ax.bar(i + (j - 1) * .26, st.median(v), .24, color=c, label=a if i == 0 else None)
    ax.set_xticks(range(4)); ax.set_xticklabels(types); ax.set_title(lab)
axs[0].set_ylabel("nJ / element"); axs[0].legend(frameon=False, fontsize=8)
fig.suptitle("Fig. 4  Energy per element, uniform, n_M, 48 threads (RAPL package; median)", y=1.02, fontsize=9)
fig.savefig(OUT + "fig4_energy.png"); plt.close(fig)
print("idle W", P0)
