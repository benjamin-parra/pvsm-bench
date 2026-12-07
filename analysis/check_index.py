#!/usr/bin/env python3
"""check_index.py: rules of the data tree. Exit code 1 if any rule fails.

1 every folder down to leaf level has README.md and one note with a unique name, with identical text
2 note names are unique in the whole repository
3 every relative link resolves
4 a leaf links only upward (its campaign) and to its own files, never to another leaf or to a figure
5 every data file matches data/CHECKSUMS.sha256, and every checksum has a file
"""
import os, re, sys, hashlib, collections
root = sys.argv[1] if len(sys.argv) > 1 else "."
D, FIG = os.path.join(root, "data"), os.path.join(root, "figures")
errs = []
def err(m): errs.append(m)
names = collections.defaultdict(list)
def depth(p): return 0 if p == D else len(os.path.relpath(p, D).split(os.sep))
notes = {}
for base in (D, FIG):
    for r, ds, fs in os.walk(base):
        if base == D and depth(r) > 4: ds[:] = []; continue
        md = [f for f in fs if f.endswith(".md") and f != "README.md"]
        if base == D or r == FIG:
            if "README.md" not in fs: err("no README.md in %s" % r)
            if base == D and len(md) != 1: err("%s needs exactly one nexus note, has %d" % (r, len(md)))
            if "README.md" in fs and md and base == D:
                if open(os.path.join(r, "README.md")).read() != open(os.path.join(r, md[0])).read(): err("README.md and %s differ in %s" % (md[0], r))
        for f in md: names[f].append(r); notes[os.path.join(r, f)] = open(os.path.join(r, f)).read()
for n, where in names.items():
    if len(where) > 1: err("name %s used %d times: %s" % (n, len(where), ", ".join(where[:3])))
LINK = re.compile(r'\]\(([^)\s]+)\)')
for p, t in notes.items():
    here = os.path.dirname(p); in_leaf = base_ok = False
    leaf = p.startswith(D) and depth(here) == 4
    for m in LINK.finditer(t):
        target = m.group(1).split("#")[0]
        if not target or target.startswith(("http://", "https://")): continue
        full = os.path.normpath(os.path.join(here, target))
        if not os.path.exists(full): err("broken link %s -> %s" % (os.path.relpath(p, root), target))
        if leaf:
            camp = os.path.normpath(os.path.dirname(here)); here_n = os.path.normpath(here)
            ok = full.startswith(here_n + os.sep) or os.path.dirname(full) == camp and full.endswith(".md")
            if not ok: err("leaf %s links outside itself and its campaign: %s" % (os.path.relpath(p, root), target))
sums = {}
cs = os.path.join(D, "CHECKSUMS.sha256")
for line in open(cs):
    h, f = line.rstrip("\n").split("  ", 1); sums[f] = h
for r, _, fs in os.walk(D):
    for f in fs:
        if f.endswith(".md") or f == "CHECKSUMS.sha256": continue
        rel = os.path.relpath(os.path.join(r, f), D)
        if rel not in sums: err("file without checksum: %s" % rel); continue
        if hashlib.sha256(open(os.path.join(r, f), "rb").read()).hexdigest() != sums[rel]: err("checksum mismatch: %s" % rel)
for f in sums:
    if not os.path.exists(os.path.join(D, f)): err("checksum without file: %s" % f)
print("%d notes, %d checksums, %d problems" % (len(notes), len(sums), len(errs)))
for e in errs[:40]: print("  ", e)
sys.exit(1 if errs else 0)
