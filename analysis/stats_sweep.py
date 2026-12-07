#!/usr/bin/env python3
"""stats_sweep.py -- the size sweeps of 2026-11-17: normal keys on Zen 5 and on Graviton5 and the uniform size sweep on Graviton5, apart from the pre-specified endpoint.

    python3 results/stats_sweep.py      # writes results/cells_sweep.csv

Same estimator and 95 % hierarchical bootstrap as stats.py (imported), but with its own random stream, so cells.csv and ratios.csv
(and every interval already in the paper) are untouched. Ratios: IPS4o / PVSM and the best x86-simd-sort setting (16 threads or all
cores, by median) / PVSM on the same (campaign, tier, type, dist, n); and normal / uniform for each algorithm (anchor, same instance and n).
"""
import csv, glob, os, collections
import numpy as np
import stats as S

HERE = S.HERE
S.rng = np.random.default_rng(20261117)           # independent stream; stats.boot_median reads the module-level rng
CAMPS = {"2026-11-17_aws-c9g-nsweep": "c9g-nsweep", "2026-11-17_aws-m8azn-metal-normal-sweep": "m8azn-normal-sweep", "2026-11-17_aws-c9g-normal-sweep": "c9g-normal-sweep"}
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
with open(os.path.join(HERE, "cells_sweep.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, cols, extrasaction="ignore"); w.writeheader(); w.writerows(cells)

print(f"cells_sweep.csv: {len(cells)} cells")
