#!/usr/bin/env python3
"""stats.py — one estimator for every figure and table of the paper (harness/protocol/PREREGISTRATION.md §3).

    python3 results/stats.py            # writes results/cells.csv and results/ratios.csv

Cell = (campaign, tier, algo, type, dist, n, threads). Levels: process (independent launch) x repetition.
  * estimator: median over all repetitions of the cell;
  * 95 % CI: hierarchical bootstrap, B = 2000: resample processes with replacement and, inside each resampled
    process, resample its repetitions with replacement; statistic = pooled median;
  * min: descriptive only (never used in a CI or a ratio);
  * failures (a launch whose manifest status is not "ok", or a row with verified = 0): the cell counts as infinity
    (status FAIL(k/total)), it is not omitted and no replacement run is substituted;
  * outliers are never removed;
  * ratio B/PVSM of medians, CI by the same bootstrap with the two cells resampled independently;
  * energy (x86 only, RAPL): pkg_energy_uj per repetition; net = package energy - idle power x time, idle power = median of
    the campaign's idle.csv (5 s windows without load).
"""
import csv, glob, json, os, collections, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
B = 2000
rng = np.random.default_rng(20261102)
SKIP = {"idle.csv", "stream.csv"}


def boot_median(arr):
    """arr: list of per-process lists. Hierarchical bootstrap of the pooled median -> (lo, hi, samples)."""
    P = len(arr)
    R = [len(a) for a in arr]
    if len(set(R)) == 1:
        m = np.asarray(arr, float)                                   # (P, R)
        pi = rng.integers(0, P, (B, P))
        ri = rng.integers(0, R[0], (B, P, R[0]))
        v = m[pi[:, :, None], ri].reshape(B, -1)
        s = np.median(v, axis=1)
    else:                                                            # ragged: rare, slow path
        s = np.empty(B)
        for b in range(B):
            vals = []
            for p in rng.integers(0, P, P):
                a = np.asarray(arr[p], float)
                vals.extend(a[rng.integers(0, len(a), len(a))])
            s[b] = np.median(vals)
    return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5)), s


def idle_watts(d):
    f = os.path.join(d, "idle.csv")
    if not os.path.exists(f):
        return None
    w = []
    for r in csv.DictReader(open(f)):
        try:
            uj, sec = float(r["uj"]), float(r["seconds"])
        except (KeyError, ValueError):
            continue
        if uj > 0 and sec > 0:
            w.append(uj / 1e6 / sec)
    return float(np.median(w)) if w else None


def cmd_key(cmd):
    g = lambda f: cmd[cmd.index(f) + 1]
    return (g("--algo"), g("--type"), g("--dist"), int(g("--n")), int(g("--threads")))


def failures(csv_path):
    """cell -> [failed launches, total launches] from the run_matrix manifest."""
    out = collections.defaultdict(lambda: [0, 0])
    mf = csv_path + ".manifest.jsonl"
    if not os.path.exists(mf):
        return out
    for line in open(mf):
        e = json.loads(line)
        if e.get("event") != "run":
            continue
        k = cmd_key(e["cmd"])
        out[k][1] += 1
        if e.get("status") != "ok":
            out[k][0] += 1
    return out


def read_rows(path):
    """Yield dicts: algo type dist n threads proc ns energy_uj time_ns verified."""
    with open(path, newline="") as fh:
        rd = csv.DictReader(fh)
        cols = rd.fieldnames or []
        for r in rd:
            if "run_id" in cols:
                yield dict(algo=r["algo"], type=r["type"], dist=r["dist"], n=int(r["n"]), threads=int(r["threads"]),
                           proc=r["run_id"], ns=float(r["ns_per_elem"]), uj=float(r.get("pkg_energy_uj") or -1),
                           time_ns=float(r["time_ns"]), ok=r["verified"] == "1")
            elif "impl" in cols:                                      # Windows W1 (Origami) schema
                algo = f"{r['impl']}_k{r['param']}" if r["impl"].startswith("origami") else r["impl"]
                dist = r["data"].split(":")[1]
                yield dict(algo=algo, type=r["dtype"], dist=dist, n=int(r["n"]), threads=int(r["threads"]),
                           proc=r["data"], ns=float(r["ns_per_elem"]), uj=-1.0, time_ns=float(r["ms"]) * 1e6,
                           ok=r["sorted_ok"] == "1" and r["fp_ok"] == "1")


def main():
    cells, boots = [], {}
    # The reuse sessions (IPS4o with a reused sorter) come last, so the bootstrap draws of the campaign cells do not change.
    for d in sorted(glob.glob(os.path.join(HERE, "2026-11-02_aws-*"))) + sorted(glob.glob(os.path.join(HERE, "2026-11-*_aws-*-reuse"))) + sorted(glob.glob(os.path.join(HERE, "2026-11-*_aws-*-reuse-[LU]"))) + sorted(glob.glob(os.path.join(HERE, "2026-12-*_aws-m8a16x-win-exp*"))):
        camp = os.path.basename(d).split("_aws-", 1)[1]
        idle = idle_watts(d)
        for f in sorted(glob.glob(os.path.join(d, "*.csv"))):
            if os.path.basename(f) in SKIP:
                continue
            tier = os.path.basename(f)[:-4]
            fails = failures(f)
            g = collections.defaultdict(lambda: collections.defaultdict(list))
            bad = collections.Counter()
            en = collections.defaultdict(list)
            for r in read_rows(f):
                k = (r["algo"], r["type"], r["dist"], r["n"], r["threads"])
                g[k][r["proc"]].append(r["ns"])
                if not r["ok"]:
                    bad[k] += 1
                if r["uj"] > 0:
                    e = r["uj"] * 1e3 / r["n"]                         # uJ -> nJ, per element
                    net = e - idle * r["time_ns"] / r["n"] if idle else None   # idle W x ns / n = nJ per element
                    en[k].append((e, net))
            for k in sorted(set(g) | set(f_ for f_, v in fails.items() if v[0])):
                nf, nt = fails[k]
                nf += bad[k]
                procs = [v for v in g[k].values()] if k in g else []
                row = dict(campaign=camp, tier=tier, algo=k[0], type=k[1], dist=k[2], n=k[3], threads=k[4],
                           processes=len(procs), reps=sum(len(v) for v in procs), failed=nf, launches=nt or len(procs))
                if nf:
                    row.update(status=f"FAIL({nf}/{row['launches']})")
                else:
                    row.update(status="ok")
                if procs:
                    allv = np.concatenate([np.asarray(v, float) for v in procs])
                    lo, hi, s = boot_median([list(v) for v in procs])
                    row.update(median=float(np.median(allv)), ci_lo=lo, ci_hi=hi, min=float(allv.min()),
                               q25=float(np.percentile(allv, 25)), q75=float(np.percentile(allv, 75)))
                    boots[(camp, tier) + k] = (s, nf, row["median"])
                    if en.get(k):
                        e = np.array([x[0] for x in en[k]]); row["energy_nj_per_elem"] = float(np.median(e))
                        if idle and all(x[1] is not None for x in en[k]):
                            row["energy_net_nj_per_elem"] = float(np.median([x[1] for x in en[k]]))
                cells.append(row)
    cols = ["campaign", "tier", "algo", "type", "dist", "n", "threads", "processes", "reps", "launches", "failed", "status",
            "median", "ci_lo", "ci_hi", "min", "q25", "q75", "energy_nj_per_elem", "energy_net_nj_per_elem"]
    with open(os.path.join(HERE, "cells.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore"); w.writeheader(); w.writerows(cells)

    # ratios: every other algorithm against pvsm (vmm in the merge study) in the same (campaign, tier, type, dist, n, threads)
    rr = []
    for k, (s, nf, m0) in boots.items():
        camp, tier, algo, t, dist, n, th = k
        base = "vmm" if tier.startswith("M") and tier[1:2].isdigit() else "pvsm"   # merge study (M1, M2): reference kernel is VMM
        ref = boots.get((camp, tier, base, t, dist, n, th))
        if ref is None and base == "pvsm":                  # tiers that carry pvsm_phases instead of pvsm (resort experiment)
            base = "pvsm_phases"; ref = boots.get((camp, tier, base, t, dist, n, th))
        if algo == base or ref is None:
            continue
        ratio = s / ref[0]
        med = m0 / ref[2]
        status = "ok" if not (nf or ref[1]) else "INF"
        rr.append(dict(campaign=camp, tier=tier, algo=algo, type=t, dist=dist, n=n, threads=th,
                       ratio_over_ref=("inf" if status == "INF" else f"{med:.4f}"),
                       ci_lo=f"{np.percentile(ratio, 2.5):.4f}", ci_hi=f"{np.percentile(ratio, 97.5):.4f}", status=status))
    with open(os.path.join(HERE, "ratios.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, list(rr[0])); w.writeheader(); w.writerows(rr)
    print(f"cells.csv: {len(cells)} cells ({sum(c['failed'] > 0 for c in cells)} with failures); ratios.csv: {len(rr)} ratios")


if __name__ == "__main__":
    main()
