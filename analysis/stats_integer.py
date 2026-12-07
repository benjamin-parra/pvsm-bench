#!/usr/bin/env python3
"""Integer sorts against PVSM on the Zen 5 metal instance (exploratory, defined after seeing results).

For the 12 unsigned cells of the primary endpoint (u32 and u64, uniform / exponential / almost sorted, n_M and n_L, 48 threads)
this reads the raw sessions of the integer-sort campaigns and writes integer_si.csv:

  s_i   = time of PVSM / time of the best of the three integer sorts (IPS2Ra, ParlayLib integer sort, DovetailSort),
          so s_i <= 1 means PVSM is the fastest of the four;
  upper = upper end of the two-sided 95% interval of s_i (hierarchical bootstrap, the same resampling as stats.py).

Which session gives each time (the rule, applied to every cell):
  * PVSM: the session that also measured the integer sort that decides the cell when that session measured PVSM
          (the pair then shares one instance reservation), otherwise the primary endpoint session (m8azn-metal-main, T1_M / T1_L).
  * each integer sort: the valid session with the most processes.
    ParlayLib and DovetailSort are taken only from the pinned sessions (radixL X6, radixR Y3, radixD Z1): the first radix
    campaign (X1 to X4) ran them unpinned and gave 7 to 30 ns per key, which is not a property of the sorts.
  * IPS4o with a reused sorter (radixR Y1 / Y2) is compared with IPS2Ra for the 'ahead of IPS4o in 9 of 12 cells' sentence.

Run it from the flat view (run_pipeline.sh does it): python3 stats_integer.py
"""
import csv, collections, glob, os
import numpy as np
import stats

HERE = os.path.dirname(os.path.abspath(__file__))
NM = {"u32": 1 << 25, "u64": 1 << 24}
NL = {"u32": 1 << 30, "u64": 1 << 29}
DISTS = ["uniform", "exponential", "almost_sorted"]
rng = np.random.default_rng(20261207)
ENERGY = {}
stats.rng = rng

SESSIONS = {   # name -> (campaign directory, csv)
    "MAIN_M": ("2026-11-02_aws-m8azn-metal-main", "T1_M"), "MAIN_L": ("2026-11-02_aws-m8azn-metal-main", "T1_L"),
    "X1": ("2026-11-02_aws-m8azn-metal-radix", "X1_radix_M"), "X2": ("2026-11-02_aws-m8azn-metal-radix", "X2_radix_L"),
    "X5": ("2026-12-03_aws-m8azn-metal-radixL", "X5_ips2ra_pvsm_L"), "X6": ("2026-12-03_aws-m8azn-metal-radixL", "X6_parlay_L"),
    "Y1": ("2026-12-03_aws-m8azn-metal-radixR", "Y1_pinned_M"), "Y2": ("2026-12-03_aws-m8azn-metal-radixR", "Y2_pinned_L"),
    "Y3": ("2026-12-03_aws-m8azn-metal-radixR", "Y3_parlay"),
    "Z1": ("2026-12-05_aws-m8azn-metal-radixD", "Z1_dts"), "Z2": ("2026-12-05_aws-m8azn-metal-radixD", "Z2_pvsm"),
}
VALID = {"ips2ra": ["X1", "X2", "X5", "Y1", "Y2"], "parlay_intsort": ["X6", "Y3"], "dtsort": ["Z1"]}


def load():
    out = {}
    for name, (camp, tier) in SESSIONS.items():
        f = os.path.join(HERE, camp, tier + ".csv")
        g = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in stats.read_rows(f):
            g[(r["algo"], r["type"], r["dist"], r["n"], r["threads"])][r["proc"]].append(r["ns"])
        out[name] = {k: [list(v) for v in d.values()] for k, d in g.items()}
        en = collections.defaultdict(list)
        for r in stats.read_rows(f):
            if r["uj"] > 0:
                en[(r["algo"], r["type"], r["dist"], r["n"], r["threads"])].append(r["uj"] * 1e3 / r["n"])   # uJ -> nJ per element
        ENERGY[name] = en
    return out


def pick(S, algo, t, d, n):
    """Valid session with the most processes for this integer sort in this cell -> (session, procs)."""
    c = [(len(S[s][(algo, t, d, n, 48)]), s) for s in VALID[algo] if (algo, t, d, n, 48) in S[s]]
    if not c:
        return None
    s = max(c, key=lambda x: (x[0], x[1]))[1]
    return s, S[s][(algo, t, d, n, 48)]


def pvsm_for(S, session, t, d, n, main):
    k = ("pvsm", t, d, n, 48)
    return (session, S[session][k]) if session in S and k in S[session] else (main, S[main][k])


def med(procs):
    return float(np.median(np.concatenate([np.asarray(p, float) for p in procs])))


def main():
    S = load()
    rows, wins, within = [], 0, 0
    for t in ("u32", "u64"):
        for d in DISTS:
            for sz, N, main_s in (("M", NM, "MAIN_M"), ("L", NL, "MAIN_L")):
                n = N[t]
                found = {a: pick(S, a, t, d, n) for a in VALID}
                found = {a: v for a, v in found.items() if v}
                lo_boot = {a: stats.boot_median(v[1])[2] for a, v in found.items()}
                best_a = min(found, key=lambda a: med(found[a][1]))
                # PVSM from the session of the deciding sort when it has one, else the endpoint session
                pv_s, pv = pvsm_for(S, found[best_a][0], t, d, n, main_s)
                pb = stats.boot_median(pv)[2]
                best_boot = np.min(np.vstack([lo_boot[a] for a in found]), axis=0)
                ratio = pb / best_boot
                s_med = med(pv) / min(med(v[1]) for v in found.values())
                lo_, hi_ = float(np.percentile(ratio, 2.5)), float(np.percentile(ratio, 97.5))
                rows.append(dict(type=t, dist=d, size=sz, n=n, pvsm_session=pv_s, best_sort=best_a, best_session=found[best_a][0],
                                 pvsm_ns=round(med(pv), 4), best_ns=round(med(found[best_a][1]), 4), s_i=round(s_med, 3),
                                 lower=round(lo_, 3), upper=round(hi_, 3)))
    cols = list(rows[0])
    with open(os.path.join(HERE, "integer_si.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
    print("integer_si.csv")
    for r in rows:
        print("  %-3s %-13s n%s  s_i=%.3f [%.3f, %.3f]  best=%s(%s) pvsm=%s" % (r["type"], r["dist"], r["size"], r["s_i"], r["lower"], r["upper"], r["best_sort"], r["best_session"], r["pvsm_session"]))
    print("faster than all three: %d of 12; upper limit <= 1.17: %d of 12" % (sum(r["s_i"] < 1 for r in rows), sum(round(r["upper"], 2) <= 1.17 for r in rows)))

    # package energy (idle included) against the integer sort that uses least energy in each cell. Only the sessions that read
    # RAPL count (the first radix session did not), and PVSM comes from the session of the sort that decides the cell when that
    # session measured PVSM, else from the endpoint session.
    er = []
    for r in rows:
        n, t, d = r["n"], r["type"], r["dist"]
        main_s = "MAIN_M" if r["size"] == "M" else "MAIN_L"
        cands = []
        for a_ in VALID:
            c = [(len(S[s_][(a_, t, d, n, 48)]), s_) for s_ in VALID[a_] if ENERGY[s_].get((a_, t, d, n, 48))]
            if c:
                s_ = max(c)[1]
                cands.append((float(np.median(ENERGY[s_][(a_, t, d, n, 48)])), a_, s_))
        if not cands:
            continue
        e_best, a_best, s_best = min(cands)
        s_p = s_best if ENERGY[s_best].get(("pvsm", t, d, n, 48)) else main_s
        e_p = float(np.median(ENERGY[s_p][("pvsm", t, d, n, 48)]))
        er.append((t, d, r["size"], e_p / e_best))
    print("energy: PVSM below the least-energy integer sort in %d of %d cells; highest ratio %.2f at %s" % (
        sum(x[3] < 1 for x in er), len(er), max(x[3] for x in er), max(er, key=lambda x: x[3])[:3]))
    for x in er:
        print("   %s %s n%s  PVSM energy / best integer sort = %.2f" % x)

    # IPS2Ra against IPS4o with a reused sorter, in the cells where both ran (radixR sessions)
    cmp_ = []
    for t in ("u32", "u64"):
        for d in DISTS:
            for sz, N, s in (("M", NM, "Y1"), ("L", NL, "Y2")):
                n = N[t]
                a, b = S[s].get(("ips2ra", t, d, n, 48)), S[s].get(("ips4o_reuse", t, d, n, 48))
                if a and b:
                    cmp_.append((t, d, sz, med(b) / med(a)))
    ahead = [c for c in cmp_ if c[3] > 1]
    print("IPS2Ra faster than IPS4o (reused) in %d of %d cells; IPS4o faster in:" % (len(ahead), len(cmp_)),
          [(c[0], c[1], c[2], round(c[3], 2)) for c in cmp_ if c[3] <= 1])
    print("ratio IPS4o/IPS2Ra range over cells: %.2f-%.2f" % (min(c[3] for c in cmp_), max(c[3] for c in cmp_)))
    # IPS2Ra default call against its reusable sorter (Y1, Y2)
    rr = []
    for s, N in (("Y1", NM), ("Y2", NL)):
        for t in ("u32", "u64"):
            for d in DISTS:
                a, b = S[s].get(("ips2ra", t, d, N[t], 48)), S[s].get(("ips2ra_reuse", t, d, N[t], 48))
                if a and b:
                    rr.append(abs(med(b) / med(a) - 1))
    print("IPS2Ra reusable sorter vs default call: within %.1f%%" % (100 * max(rr)))


if __name__ == "__main__":
    main()
