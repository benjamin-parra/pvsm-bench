#!/usr/bin/env python3
"""plot_buffers.py: heat map of the time of each (L1, L2) pair relative to the shipped pair (32, 4096), geometric mean over the
7 merge cells. Usage: python3 -I plot_buffers.py [out.pdf]   (run in this directory)"""
import csv, glob, math, statistics as st, collections, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
out = sys.argv[1] if len(sys.argv) > 1 else "F18_buffer_sweep.pdf"
proc = collections.defaultdict(dict)
for f in glob.glob("M4_*.csv"):
    n = f[3:-4]
    for x in csv.DictReader(open(f)):
        proc[(x["type"], x["dist"], x["n"])].setdefault(n, []).append(float(x["ns_per_elem"]))
med = {k: {n: st.median(v) for n, v in d.items()} for k, d in proc.items()}
gm = lambda xs: math.exp(st.mean(math.log(x) for x in xs))
L1 = [16, 32, 64, 128, 256]; L2 = [1024, 2048, 4096, 8192, 16384, 32768]
v = [[100 * (gm([m[f"L1_{a}_L2_{b}"] / m["L1_32_L2_4096"] for m in med.values()]) - 1) for b in L2] for a in L1]
cmap = LinearSegmentedColormap.from_list("cove", ["#2a78d6", "#f0efec", "#e34948"])
plt.rcParams.update({"font.size": 7, "font.family": "serif"})
fig, ax = plt.subplots(figsize=(3.4, 2.1))
im = ax.imshow(v, cmap=cmap, norm=TwoSlopeNorm(0, -12, 40), aspect="auto")
for i, a in enumerate(L1):
    for j, b in enumerate(L2):
        x = v[i][j]
        ax.text(j, i, f"{x:+.1f}".replace("-", "−"), ha="center", va="center", fontsize=6,
                color="black", fontweight="bold" if (a == 32 and b == 4096) else "normal")
ax.add_patch(plt.Rectangle((L2.index(4096) - .5, L1.index(32) - .5), 1, 1, fill=False, ec="black", lw=1.4))
ax.set_xticks(range(6)); ax.set_xticklabels([f"{b:,}".replace(",", " ") for b in L2])
ax.set_yticks(range(5)); ax.set_yticklabels([str(a) for a in L1])
ax.set_xlabel("L2 buffer (keys)"); ax.set_ylabel("L1 buffer (keys)")
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
cb = fig.colorbar(im, ax=ax, pad=0.02, aspect=14); cb.set_label("time vs (32, 4096), %", fontsize=6.5)
cb.outline.set_visible(False); cb.ax.tick_params(labelsize=6, length=2)
fig.tight_layout(pad=0.3); fig.savefig(out)
print("saved", out); print([[round(x, 1) for x in r] for r in v])
