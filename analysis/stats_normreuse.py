#!/usr/bin/env python3
"""stats_normreuse.py -- IPS4o with a reused output buffer on normal keys (sessions of 2026-12-08), PVSM as the anchor of each session.

    python3 stats_normreuse.py          # run it from build/flat (see run_pipeline.sh): writes cells_normreuse.csv and ratios_normreuse.csv

The campaign of 2026-11-09 (stats_normal.py) ran IPS4o with its default call, which allocates the output inside the timed region and favors PVSM.
These sessions ran on new instances of the same types, with the same PVSM source, and IPS4o with reused buffers (algo ips4o_reuse), so the ratio
IPS4o / PVSM on normal keys compares like with like. The x86-simd-sort ratios of the table stay those of stats_normal.py.

Same estimator and 95 % hierarchical bootstrap as stats.py (imported), but with its own random stream, so cells.csv and ratios.csv
(and every interval already in the paper) are untouched. Ratios: IPS4o / PVSM and the best x86-simd-sort setting (16 threads or all
cores, by median) / PVSM on the same (campaign, tier, type, dist, n); and normal / uniform for each algorithm (anchor, same instance and n).
"""
import csv, glob, os, collections
import numpy as np
import stats as S

HERE = S.HERE
S.rng = np.random.default_rng(20261208)           # independent stream; stats.boot_median reads the module-level rng
CAMPS = {"2026-12-08_aws-m8azn-metal-normreuse": "m8azn-metal-normreuse", "2026-12-08_aws-c9g-normreuse": "c9g-normreuse"}
cells, boots = [], {}
for d, camp in CAMPS.items():
    d = os.path.join(HERE, d)
    idle = S.idle_watts(d)
    for f in sorted(glob.glob(os.path.join(d, "*.csv"))):
        if os.path.basename(f) in S.SKIP:
            continue
        tier = os.path.basename(f)[:-4]
        fails = S.failures(f)
        g = collections.defaultdict(lambda: collections.defaultdict(list)); bad = collections.Counter(); en = collections.defaultdict(list)
        for r in S.read_rows(f):
            k = (r["algo"], r["type"], r["dist"], r["n"], r["threads"])
            g[k][r["proc"]].append(r["ns"])
            if not r["ok"]:
                bad[k] += 1
            if r["uj"] > 0:
                e = r["uj"] * 1e3 / r["n"]
                en[k].append((e, e - idle * r["time_ns"] / r["n"] if idle else None))
        for k in sorted(g):
            nf, nt = fails[k]; nf += bad[k]
            procs = [list(v) for v in g[k].values()]
            allv = np.concatenate([np.asarray(v, float) for v in procs])
            lo, hi, s = S.boot_median(procs)
            row = dict(campaign=camp, tier=tier, algo=k[0], type=k[1], dist=k[2], n=k[3], threads=k[4], processes=len(procs),
                       reps=sum(len(v) for v in procs), failed=nf, launches=nt or len(procs), status="ok" if not nf else f"FAIL({nf})",
                       median=float(np.median(allv)), ci_lo=lo, ci_hi=hi, min=float(allv.min()),
                       q25=float(np.percentile(allv, 25)), q75=float(np.percentile(allv, 75)))
            if en.get(k):
                row["energy_nj_per_elem"] = float(np.median([x[0] for x in en[k]]))
                if idle and all(x[1] is not None for x in en[k]):
                    row["energy_net_nj_per_elem"] = float(np.median([x[1] for x in en[k]]))
            boots[(camp, tier, k)] = (s, row["median"]); cells.append(row)
cols = ["campaign", "tier", "algo", "type", "dist", "n", "threads", "processes", "reps", "launches", "failed", "status",
        "median", "ci_lo", "ci_hi", "min", "q25", "q75", "energy_nj_per_elem", "energy_net_nj_per_elem"]
with open(os.path.join(HERE, "cells_normreuse.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, cols, extrasaction="ignore"); w.writeheader(); w.writerows(cells)

def ratio(num, den):
    s = num[0] / den[0]
    return num[1] / den[1], float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))
out = []
def add(kind, camp, tier, t, dist, n, th, a, b, r):
    out.append(dict(kind=kind, campaign=camp, tier=tier, type=t, dist=dist, n=n, threads=th, num=a, den=b,
                    ratio=f"{r[0]:.4f}", ci_lo=f"{r[1]:.4f}", ci_hi=f"{r[2]:.4f}"))
tiers = sorted({(c, t) for (c, t, _k) in boots})
for camp, tier in tiers:
    keys = [k for (c, t, k) in boots if (c, t) == (camp, tier)]
    for (t, dist, n) in sorted({(k[1], k[2], k[3]) for k in keys}):
        phys = max(k[4] for k in keys if k[1:4] == (t, dist, n))
        pv = boots.get((camp, tier, ("pvsm", t, dist, n, phys)))
        if pv is None:
            continue
        ip = boots.get((camp, tier, ("ips4o_reuse", t, dist, n, phys)))
        if ip: add("ips4o_reuse_over_pvsm", camp, tier, t, dist, n, phys, "ips4o_reuse", "pvsm", ratio(ip, pv))
        xs = [boots[(camp, tier, k)] for k in keys if k[0] == "xss_omp" and k[1:4] == (t, dist, n)]
        if xs:
            best = min(xs, key=lambda b: b[1]); add("xss_best_over_pvsm", camp, tier, t, dist, n, phys, "xss_omp(best)", "pvsm", ratio(best, pv))
    for (a, t, n, th) in sorted({(k[0], k[1], k[3], k[4]) for k in keys}):
        nor = boots.get((camp, tier, (a, t, "normal", n, th))); uni = boots.get((camp, tier, (a, t, "uniform", n, th)))
        if nor and uni: add("normal_over_uniform", camp, tier, t, "normal/uniform", n, th, a, a, ratio(nor, uni))
with open(os.path.join(HERE, "ratios_normreuse.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
print(f"cells_normreuse.csv: {len(cells)} cells; ratios_normreuse.csv: {len(out)} ratios")
