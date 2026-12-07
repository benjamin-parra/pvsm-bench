#!/usr/bin/env python3
"""DRAM traffic on Zen 5 metal. Calibration: (passes6 - passes1)/5 of each counter against the known volume of calib_bw.
Sorts: ((reps6 - reps1)/5) of the algorithm minus the same of noop, as a multiple of n*w. usage: analyze_traffic.py <dir>"""
import os, sys, csv, glob, re, statistics as st
D = sys.argv[1]
def ev(f):
    d = {}
    for l in open(f):
        p = l.strip().split(',')
        if len(p) > 2 and p[0].replace('.', '').isdigit(): d[p[2]] = d.get(p[2], 0) + float(p[0])
    return d
E = sorted({k for f in glob.glob(D + '/calib_read_p1_k1.csv') for k in ev(f) if k not in ('cycles', 'instructions')})
print("== calibracion: bytes contados / tamano del arreglo, por pasada (esperado: read 1R 0W; copy 2R 1W; copynt 1R 1W)")
for m in ('read', 'copy', 'copynt'):
    for e in E:
        v = [(ev(f'{D}/calib_{m}_p6_k{k}.csv')[e] - ev(f'{D}/calib_{m}_p1_k{k}.csv')[e]) / 5 * 64 / (2 * 2**30) for k in (1, 2, 3)]
        print(f"{m:7s} {e:40s} {st.median(v):.3f}  [{min(v):.3f}, {max(v):.3f}]")
print("== ordenamientos: multiplo de n*w, neto de noop (mediana de rondas [min, max]); noop = base restada por orden")
cells = sorted({(m.group(2), int(m.group(3))) for f in glob.glob(D + '/stat_*.csv') for m in [re.match(r'stat_(.+)_(u32|u64)_n(\d+)_r1_k1', os.path.basename(f))] if m})
for t, n in cells:
    w = int(t[1:]) // 8
    ks = [k for k in (1, 2) if os.path.exists(f'{D}/stat_noop_{t}_n{n}_r6_k{k}.csv')]
    per = lambda a, k, e: (ev(f'{D}/stat_{a}_{t}_n{n}_r6_k{k}.csv')[e] - ev(f'{D}/stat_{a}_{t}_n{n}_r1_k{k}.csv')[e]) / 5 * 64 / (2**n * w)
    print(f"-- {t} 2^{n}  rondas={len(ks)}")
    for a in ('noop', 'pvsm', 'ips4o', 'ips4o_reuse', 'xss_omp'):
        if not os.path.exists(f'{D}/stat_{a}_{t}_n{n}_r6_k1.csv'): continue
        ns = [float(r['ns_per_elem']) for k in ks for r in csv.DictReader(open(f'{D}/run_{a}_{t}_n{n}_r6_k{k}.csv')) if r['verified'] == '1']
        out = []
        for e in E:
            v = [per(a, k, e) - (0 if a == 'noop' else per('noop', k, e)) for k in ks]
            out.append("%s=%.2f [%.2f,%.2f]" % (e.replace('ls_any_fills_from_sys.', 'ls.').replace('l2_fill_rsp_src.', 'l2.'), st.median(v), min(v), max(v)))
        print(f"{a:12s} ns/key={st.median(ns):.4f} | " + " | ".join(out))
