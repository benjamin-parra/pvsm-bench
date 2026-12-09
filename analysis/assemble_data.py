#!/usr/bin/env python3
"""assemble_data.py: copies the AWS campaign directories into the hierarchical tree
data/<platform>/<study>/<campaign>/<leaf>/ and writes data/CHECKSUMS.sha256 and analysis/assembly-log.json.

A leaf is the set of files that share a base name (result table, its manifest, its log). Files that
belong to no result table go to the leaf `run-info`. Compiled binaries and third-party libraries are not
copied (their SHA-256 stays in the manifests). The only edit to a raw file is the redaction recorded in
assembly-log.json (original and new SHA-256).
"""
import argparse, hashlib, json, os, re, shutil, collections

ap = argparse.ArgumentParser(); ap.add_argument("--results", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); R, O = a.results, a.out

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def layout(s):
    if s.startswith("c9g"):
        plat = "graviton5-arm"
        if re.search(r'levelA|smoke|mini$', s): st = "preliminary-and-smoke"
        elif s in ("c9g-main", "c9g-nsweep"): st = "endpoint-scaling-sweeps"
        elif re.search(r'normal|normreuse', s): st = "normal-keys"
        elif re.search(r'merge|resort', s): st = "merge-and-kernel-studies"
        elif s.endswith("ska"): st = "integer-and-library-references"
        elif s.startswith("c9g-reuse"): st = "sorter-reuse-and-buffers"
        else: st = "arm-specific-studies"
    elif re.search(r'^(m6a|m7a|m8a)-gen$', s):
        plat, st = "generations-zen3-4-5", "generation-sweep"
    elif "win" in s:
        plat, st = "zen5-windows", "origami-comparison"
        if "levelB" in s: st = "origami-comparison"
    else:
        plat = "zen5-x86-linux"
        if re.search(r'levelA|levelB|smoke|mini$', s): st = "preliminary-and-smoke"
        elif s.endswith("metal-main"): st = "endpoint-scaling-sweeps"
        elif re.search(r'refs|radix', s): st = "integer-and-library-references"
        elif re.search(r'merge|kernel|resort|shuf|clang|shuffle', s): st = "merge-and-kernel-studies"
        elif re.search(r's3|traffic|mergereads|ntstore|phases|xssthreads|roofline', s): st = "energy-traffic-phases"
        elif re.search(r'normal|normreuse', s): st = "normal-keys"
        elif re.search(r'reuse|buffers', s): st = "sorter-reuse-and-buffers"
        elif "isa" in s: st = "isa-control"
        else: st = "other"
    return plat, st

BIN_RE = re.compile(r'\.(exe|dll|pdb)$|\.so(\.\d+)*$')
def is_binary_dir(n): return n.startswith("binary") or n == "bin"
def is_elf(p):
    try: return open(p, "rb").read(4) in (b"\x7fELF", b"MZ\x90\x00"[:2] + b"\x90\x00")
    except OSError: return False

STEM = re.compile(r'^(.*?)(\.csv\.manifest\.jsonl|\.csv|\.log|\.err|\.matrix|\.txt|\.manifest\.jsonl)$')
RUN_LEVEL = {"machine", "run", "apt", "progress", "umc_check", "compress_micro", "idle", "stream", "sweep", "build", "smoke", "STAGE", "DONE", "CURRENT", "FAIL"}
REDACT = []   # (compiled regex, replacement) pairs, loaded from analysis/redactions.private.json when it exists (not published)
_rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "redactions.private.json")
if os.path.exists(_rp):
    REDACT = [(re.compile(a_), b_) for a_, b_ in json.load(open(_rp))]

log = {"campaigns": {}, "excluded": [], "redacted": []}
sums = []
if os.path.exists(O): shutil.rmtree(O)
dirs = sorted(d for d in os.listdir(R) if "_aws-" in d and os.path.isdir(os.path.join(R, d)))
for d in dirs:
    s = d.split("_aws-", 1)[1]; plat, st = layout(s)
    src = os.path.join(R, d); base = os.path.join(O, plat, st, d)
    top = sorted(os.listdir(src))
    # which stems are measurement leaves (they have a result table)
    stems = collections.OrderedDict()
    for f in top:
        m = STEM.match(f)
        if m and os.path.isfile(os.path.join(src, f)): stems.setdefault(m.group(1), []).append(f)
    leaves_stem = {k for k, v in stems.items() if any(x.endswith(".csv") or x.endswith(".csv.manifest.jsonl") for x in v) and k not in RUN_LEVEL}
    many = len(leaves_stem) > 40
    def leaf_of(f):
        m = STEM.match(f)
        if m and m.group(1) in leaves_stem:
            return m.group(1).split("_")[0] if many else m.group(1)
        return "run-info"
    entries = []
    for f in top:
        p = os.path.join(src, f)
        if os.path.isdir(p):
            if is_binary_dir(f): log["excluded"].append("%s/%s (directory of compiled binaries)" % (d, f)); continue
            for r_, _, fs in os.walk(p):
                for g in fs:
                    q = os.path.join(r_, g)
                    if BIN_RE.search(g) or is_elf(q): log["excluded"].append("%s/%s (binary)" % (d, os.path.relpath(q, src))); continue
                    entries.append(("run-info", os.path.relpath(q, src), q))
        else:
            if BIN_RE.search(f) or is_elf(p): log["excluded"].append("%s/%s (binary)" % (d, f)); continue
            entries.append((leaf_of(f), f, p))
    for leaf, rel, p in entries:
        dst = os.path.join(base, leaf, os.path.basename(rel) if leaf != "run-info" or os.sep not in rel else rel)
        if dst.endswith(".md"):                      # the run notes written during a campaign keep their text but not the .md name
            dst = dst[:-3] + ".txt" if os.path.basename(dst) != "README.md" else os.path.join(os.path.dirname(dst), "RUN-NOTES.txt")
            log.setdefault("renamed", []).append({"from": "%s/%s" % (d, rel), "to": os.path.relpath(dst, O), "reason": "avoid a clash with the navigation notes"})
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = open(p, "rb").read()
        newdata = data
        if rel.endswith(".txt"):
            t = data.decode("utf-8", "ignore"); t2 = t
            for rx, sub in REDACT: t2 = rx.sub(sub, t2)
            if t2 != t:
                newdata = t2.encode()
                log["redacted"].append({"file": "%s/%s" % (d, rel), "sha256_original": sha(p), "sha256_published": hashlib.sha256(newdata).hexdigest(), "change": "a comment naming a private machine"})
        open(dst, "wb").write(newdata)
        sums.append("%s  %s" % (hashlib.sha256(newdata).hexdigest(), os.path.relpath(dst, O)))
    log["campaigns"][d] = {"platform": plat, "study": st, "leaves": sorted({e[0] for e in entries}), "files": len(entries)}
os.makedirs(O, exist_ok=True)
open(os.path.join(O, "CHECKSUMS.sha256"), "w").write("\n".join(sorted(sums, key=lambda x: x.split("  ", 1)[1])) + "\n")
json.dump(log, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assembly-log.json"), "w"), indent=1)
print(len(dirs), "campaigns,", sum(c["files"] for c in log["campaigns"].values()), "files copied,", len(log["excluded"]), "excluded,", len(log["redacted"]), "redacted")
c = collections.Counter((v["platform"], v["study"]) for v in log["campaigns"].values())
for k, n in sorted(c.items()): print("  %-24s %-34s %d" % (k[0], k[1], n))
