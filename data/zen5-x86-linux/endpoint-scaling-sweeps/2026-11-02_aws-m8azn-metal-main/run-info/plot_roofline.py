import csv, collections, statistics as st, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": .25, "figure.dpi": 150, "savefig.bbox": "tight"})
C = {"pvsm": "#0072B2", "ips4o": "#D55E00", "xss_omp": "#009E73"}; M = {"pvsm": "o", "ips4o": "^", "xss_omp": "D"}
bw = {int(r["threads"]): float(r["copy"]) * 1e6 for r in csv.DictReader(open("stream.csv"))}   # bytes/s (STREAM copy, explicit r+w)
Ts = sorted(bw)
d = collections.defaultdict(list)
for x in csv.DictReader(open("T2_scaling.csv")): d[(x["algo"], x["type"], int(x["threads"]))].append(float(x["ns_per_elem"]))
med = {k: st.median(v) for k, v in d.items()}
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.5))
for ax, (t, s) in zip(axs, [("u32", 4), ("u64", 8)]):
    T = np.array(Ts, float)
    floor = 4 * s / np.array([bw[k] for k in Ts]) * 1e9           # 2 passes x (read+write) x s bytes / element
    ideal = med[("pvsm", t, 1)] / T                                  # measured 1-thread PVSM time scaled linearly
    bound = np.maximum(ideal, floor)
    ax.plot(T, floor, ":", color="k", lw=1.2, label="memory floor: 4·s B/elem ÷ STREAM-copy(T)")
    ax.plot(T, ideal, "--", color=C["pvsm"], lw=1, label="compute ceiling: PVSM(T=1)/T")
    ax.fill_between(T, 1e-3, bound, color="#bbbbbb", alpha=.35, lw=0)
    for a in ("pvsm", "ips4o", "xss_omp"):
        ks = sorted(k[2] for k in med if k[0] == a and k[1] == t)
        ax.plot(ks, [med[(a, t, k)] for k in ks], "-" + M[a], color=C[a], ms=5, lw=1.3, label=a)
    e = med[("pvsm", t, 48)] / bound[-1]
    ax.annotate(f"PVSM @48: {e:.1f}× above bound", (48, med[("pvsm", t, 48)]), (1.3, 0.035 if t == "u32" else 0.06), fontsize=7,
                arrowprops=dict(arrowstyle="-", lw=.5))
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_ylim(0.02 if t == "u32" else 0.04, 30)
    ax.set_title(f"{t}, n = 2^27"); ax.set_xlabel("threads")
axs[0].set_ylabel("ns / element"); axs[0].legend(frameon=False, fontsize=6.5, loc="upper right")
fig.suptitle("Roofline (scaling form), draft: grey region is unreachable under the model", y=1.03, fontsize=9)
fig.savefig("figures/fig_roofline_draft.png")
for t, s in (("u32", 4), ("u64", 8)):
    fl = 4 * s / bw[48] * 1e9; i48 = med[("pvsm", t, 1)] / 48
    print(t, "floor@48 %.3f ns, ideal@48 %.3f ns, measured %.3f ns, STREAM copy %.0f GB/s" % (fl, i48, med[("pvsm", t, 48)], bw[48]/1e9))
