#!/usr/bin/env python3
"""flat_view.py: rebuilds, with symbolic links, the flat layout that the analysis scripts read
(<root>/<campaign>/<file>) from the hierarchical tree data/<platform>/<study>/<campaign>/<leaf>/<file>.

    python3 analysis/flat_view.py --data data --out build/flat

The scripts stats.py, stats_normal.py, stats_sweep.py and make_figures.py are copied next to the view and run
unchanged, so the published tree and the numbers in the paper are tied by the same code that made them.
"""
import argparse, os, shutil
ap = argparse.ArgumentParser(); ap.add_argument("--data", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
D, O = os.path.abspath(a.data), os.path.abspath(a.out)
if os.path.exists(O): shutil.rmtree(O)
os.makedirs(O)
n = 0
for plat in sorted(os.listdir(D)):
    pp = os.path.join(D, plat)
    if not os.path.isdir(pp): continue
    for study in sorted(os.listdir(pp)):
        sp = os.path.join(pp, study)
        if not os.path.isdir(sp): continue
        for camp in sorted(os.listdir(sp)):
            cp = os.path.join(sp, camp)
            if not os.path.isdir(cp): continue
            for leaf in sorted(os.listdir(cp)):
                lp = os.path.join(cp, leaf)
                if not os.path.isdir(lp): continue
                for r, _, fs in os.walk(lp):
                    for f in fs:
                        if f.endswith(".md"): continue
                        src = os.path.join(r, f); dst = os.path.join(O, camp, os.path.relpath(src, lp))
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        if os.path.lexists(dst): raise SystemExit("name clash in %s: %s" % (camp, os.path.relpath(src, lp)))
                        os.symlink(src, dst); n += 1
print(n, "links in", O)
