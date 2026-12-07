#!/usr/bin/env python3
"""H1 with the allocation timed (Zen 5 metal, primary endpoint, 48 threads).

pvsm_res is PVSM with the first write to its output buffer inside the timer. The rivals keep their default call (IPS4o builds
its buffers inside the call) and x86-simd-sort. For each of the 24 primary cells this writes timed_alloc.csv:
  slowdown = time of pvsm_res / time of pvsm (campaign session);
  s_i      = time of pvsm_res / time of the best of ips4o and xss_omp, with its two-sided 95% interval (hierarchical bootstrap).
Run from the flat view (run_pipeline.sh does it): python3 stats_timed_alloc.py
"""
import collections, csv, os
import numpy as np
import stats

HERE = os.path.dirname(os.path.abspath(__file__))
stats.rng = np.random.default_rng(20261207)
NM = {"u32": 1 << 25, "f32": 1 << 25, "u64": 1 << 24, "f64": 1 << 24}
NL = {"u32": 1 << 30, "f32": 1 << 30, "u64": 1 << 29, "f64": 1 << 29}
CAMP = "2026-11-02_aws-m8azn-metal-main"


def load(tier):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in stats.read_rows(os.path.join(HERE, CAMP, tier + ".csv")):
        g[(r["algo"], r["type"], r["dist"], r["n"], r["threads"])][r["proc"]].append(r["ns"])
    return {k: [list(v) for v in d.values()] for k, d in g.items()}


def med(p):
    return float(np.median(np.concatenate([np.asarray(x, float) for x in p])))


def main():
    rows = []
    for tier, N, size in (("T1_M", NM, "M"), ("T1_L", NL, "L")):
        S = load(tier)
        for t in ("u32", "f32", "u64", "f64"):
            for d in ("uniform", "exponential", "almost_sorted"):
                n = N[t]
                get = lambda a: S.get((a, t, d, n, 48))
                pr, pv, io, xs = get("pvsm_res"), get("pvsm"), get("ips4o"), get("xss_omp")
                if not (pr and io and xs):
                    continue
                bp = stats.boot_median(pr)[2]
                best = np.minimum(stats.boot_median(io)[2], stats.boot_median(xs)[2])
                r = bp / best
                rows.append(dict(type=t, dist=d, size=size, n=n, slowdown=round(med(pr) / med(pv), 3) if pv else "",
                                 s_i=round(med(pr) / min(med(io), med(xs)), 3), lower=round(float(np.percentile(r, 2.5)), 3),
                                 upper=round(float(np.percentile(r, 97.5)), 3)))
    with open(os.path.join(HERE, "timed_alloc.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    sl = [r["slowdown"] for r in rows if r["slowdown"] != ""]
    print("timed_alloc.csv: %d cells" % len(rows))
    print("pvsm_res over pvsm: %.0f%% to %.0f%% slower, median %.0f%%" % (100 * (min(sl) - 1), 100 * (max(sl) - 1), 100 * (np.median(sl) - 1)))
    print("fastest (s_i <= 1): %d of %d; upper limit < 1.2: %d of %d" % (sum(r["s_i"] <= 1 for r in rows), len(rows), sum(r["upper"] < 1.2 for r in rows), len(rows)))
    for r in rows:
        if r["s_i"] > 1:
            print("   behind: %s %s n%s s_i=%.2f [%.2f, %.2f]" % (r["type"], r["dist"], r["size"], r["s_i"], r["lower"], r["upper"]))


if __name__ == "__main__":
    main()
