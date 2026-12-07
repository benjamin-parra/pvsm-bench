#!/usr/bin/env python3
"""build_nexus.py: writes the navigation nodes of the data tree.

Every folder gets a nexus note with a unique name (<name>.md, the node Obsidian shows in its graph) and an
identical README.md (what GitHub opens first). Leaves (one measurement each) link only upward, to their
campaign. Facts come from the files; nothing is typed by hand except analysis/roles.csv and the layout rules.

    python3 analysis/build_nexus.py --data data --results RESULTS --paper PAPER_DIR --figures figures
"""
import argparse, csv, json, os, re, collections, subprocess, shutil

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True); ap.add_argument("--results", required=True); ap.add_argument("--paper", required=True); ap.add_argument("--figures", required=True)
a = ap.parse_args(); D, RES, PAP, FIG = a.data, a.results, a.paper, a.figures
HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda p: open(p, errors="ignore").read() if os.path.isfile(p) else ""
rel = lambda src, dst: os.path.relpath(dst, os.path.dirname(src))
size_mb = lambda p: sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs) / 1e6

# ---------- evidence from the analysis scripts (which figure reads which campaign)
cells = collections.Counter()
for fn in ("cells.csv", "cells_normal.csv", "cells_sweep.csv"):
    p = os.path.join(RES, fn)
    if os.path.exists(p):
        for r in csv.DictReader(open(p)): cells[r["campaign"]] += 1
mf = read(os.path.join(RES, "make_figures.py"))
alias = {m.group(1): m.group(2) for m in re.finditer(r'^([A-Z][A-Za-z0-9_]*)\s*=\s*"([a-z0-9-]+)"', mf, re.M)}
for m in re.finditer(r'^([A-Z][A-Za-z0-9_, ]*)=\s*((?:"[a-z0-9-]+"\s*,?\s*)+)$', mf, re.M):
    names = [x.strip() for x in m.group(1).split(",") if x.strip()]; vals = re.findall(r'"([a-z0-9-]+)"', m.group(2))
    if len(names) == len(vals): alias.update(dict(zip(names, vals)))
sec_camps = {}
for s in re.split(r'^# ---- ', mf, flags=re.M)[1:]:
    fid = re.match(r'(F[0-9]+[a-z]?)', s)
    if not fid: continue
    used = {c for c in cells if re.search(r'["\']%s["\']' % re.escape(c), s)}
    used |= {v for k, v in alias.items() if re.search(r'\b%s\b' % re.escape(k), s) and v in cells}
    used |= {x.split("_aws-", 1)[1] for x in re.findall(r'(\d{4}-\d{2}-\d{2}_aws-[a-z0-9-]+)', s)}
    sec_camps.setdefault(fid.group(1), set()).update(used)
roles = {r["campaign"]: r for r in csv.DictReader(open(os.path.join(HERE, "roles.csv")))}

# ---------- paper figures
paper_fig = collections.OrderedDict()
for base, kind in ((os.path.join(PAP, "sections"), "paper"), (os.path.join(PAP, "supplement"), "supplement")):
    for fn in sorted(os.listdir(base)):
        if fn.endswith(".tex"):
            t = read(os.path.join(base, fn))
            for m in re.finditer(r'\\includegraphics(?:\[[^\]]*\])?\{(?:final/)?([^}]+)\}.*?(?:\\caption\{(.*?)\}\s*\\label\{([^}]*)\})', t, re.S):
                paper_fig.setdefault(m.group(1), []).append((kind, fn, m.group(3), re.sub(r"\s+", " ", re.sub(r"\\[a-zA-Z]+\*?|[{}$~]", "", m.group(2)))[:170]))
def figure_campaigns(k):
    m = re.match(r'(F[0-9]+[a-z]?)', k); out = set()
    if m:
        for sid, cs in sec_camps.items():
            if sid == m.group(1): out |= cs
    return out
# the figure files themselves: previews rendered from the final PDFs
os.makedirs(FIG, exist_ok=True)
for k in paper_fig:
    src = None
    for cand in (os.path.join(PAP, "figures", "final", k + ".pdf"), os.path.join(RES, "figures_final", k + ".pdf")):
        if os.path.exists(cand): src = cand; break
    if src:
        shutil.copy(src, os.path.join(FIG, k + ".pdf"))
        subprocess.run(["pdftoppm", "-r", "90", "-png", "-singlefile", src, os.path.join(FIG, k)], check=False)

# ---------- walk the data tree
NODE = {}            # path -> dict(name, level, parent, children)
def name_for(path):
    parts = os.path.relpath(path, D).split(os.sep) if path != D else []
    if not parts: return "pvsm-data"
    if len(parts) == 1: return parts[0]
    if len(parts) == 2: return parts[0] + "--" + parts[1]
    if len(parts) == 3: return parts[2]
    short = parts[2].split("_aws-", 1)[1]
    return short + "--" + parts[3]
for root, dirs, files in os.walk(D):
    dirs.sort()
    depth = 0 if root == D else len(os.path.relpath(root, D).split(os.sep))
    if depth > 4: dirs[:] = []; continue
    NODE[root] = dict(name=name_for(root), level=depth, parent=os.path.dirname(root) if depth else None, children=[os.path.join(root, d) for d in dirs] if depth < 4 else [])
    if depth == 4: dirs[:] = []
# subfolders below a leaf (for example run-info/figures) belong to the leaf: no nodes of their own

def link(frm, to, text=None): return "[%s](%s)" % (text or NODE[to]["name"], rel(os.path.join(frm, "x.md"), os.path.join(to, NODE[to]["name"] + ".md")))
def fig_embed(frm, k): return "[![%s](%s)](%s)" % (k, rel(os.path.join(frm, "x.md"), os.path.join(FIG, k + ".png")), rel(os.path.join(frm, "x.md"), os.path.join(FIG, k + ".md")))

def campaigns_under(path):
    return [p for p, n in NODE.items() if n["level"] == 3 and p.startswith(path + os.sep) or (n["level"] == 3 and path == D)]
def short_of(p): return os.path.basename(p).split("_aws-", 1)[1]

def machine_of(p):
    t = ""
    for r_, _, fs in os.walk(p):
        if "machine.txt" in fs: t = read(os.path.join(r_, "machine.txt")); break
    inst = (re.search(r'instance-type=(\S+)', t) or [None, ""])[1]; cpu = (re.search(r'Model name:\s*(.+)', t) or [None, ""])[1].strip(); n = (re.search(r'^CPU\(s\):\s*(\d+)', t, re.M) or [None, ""])[1]
    src = "declared" if inst else ""
    if not inst:
        fam = {("EPYC 9R05", "48"): "m8azn.metal-12xl", ("EPYC 9R45", "64"): "m8a.16xlarge", ("EPYC 9R45", "32"): "m8a.8xlarge", ("EPYC 9R45", "4"): "m8a.xlarge", ("EPYC 9R14", "64"): "m7a.16xlarge", ("EPYC 7R13", "64"): "m6a.16xlarge"}
        for (k, c), v in fam.items():
            if k in cpu and c == n: inst, src = v, "inferred from CPU and threads"; break
        if not inst and n in ("64", "4") and ("Neoverse" in t or "aarch64" in t): inst, src = {"64": "c9g.16xlarge", "4": "c9g.xlarge"}[n], "inferred from architecture and threads"
        if not inst:
            for pre, v in (("m8a16x", "m8a.16xlarge"), ("m8a8x", "m8a.8xlarge")):
                if "_aws-" + pre in p: inst, src = v, "inferred from the directory name"
    return inst or "not recorded", cpu or "n/a", n or "n/a", src

def status_of(p):
    names = set()
    for r_, _, fs in os.walk(p): names |= set(fs)
    return "FAIL" if "FAIL" in names else ("DONE" if any(x.startswith("DONE") for x in names) else "no marker")

def csv_summary(path):
    """Distinct values of the standard columns, or just rows and columns."""
    try:
        rows = list(csv.DictReader(open(path, errors="ignore")))
    except Exception: return None
    if not rows: return dict(rows=0, cols=[])
    cols = [c for c in rows[0].keys() if c is not None]; out = dict(rows=len(rows), cols=cols)
    for c in ("algo", "type", "dist", "threads"):
        if c in cols: out[c] = sorted({r[c] for r in rows if r.get(c)}, key=lambda x: (len(x), x))
    if "n" in cols:
        ns = []
        for r in rows:
            try: ns.append(int(r["n"]))
            except (ValueError, TypeError): pass
        if ns: out["n"] = (min(ns), max(ns))
    return out

def leaf_note(path):
    n = NODE[path]; camp = n["parent"]; camp_name = NODE[camp]["name"]; leaf = os.path.basename(path)
    files = sorted(os.path.relpath(os.path.join(r_, f), path) for r_, _, fs in os.walk(path) for f in fs if f not in ("README.md",) and not f.endswith(".md"))
    body = ["---", "type: leaf", "id: %s" % n["name"], "campaign: %s" % camp_name, "---", "", "# %s" % n["name"], "",
            "Up: %s" % link(path, camp), "", "Measurement unit `%s` of campaign `%s`. This node links only upward." % (leaf, camp_name), ""]
    csvs = [f for f in files if f.endswith(".csv")]
    if csvs and len(csvs) <= 3:
        for f in csvs:
            s = csv_summary(os.path.join(path, f))
            if not s: continue
            body += ["## `%s`" % f, "", "| Item | Value |", "|---|---|", "| Rows | %d |" % s["rows"]]
            for c in ("algo", "type", "dist"):
                if c in s: body.append("| %s | %s |" % (c, ", ".join(s[c][:14]) + (" ..." if len(s[c]) > 14 else "")))
            if "n" in s: body.append("| n | %d to %d |" % s["n"])
            if "threads" in s: body.append("| threads | %s |" % ", ".join(s["threads"]))
            body += ["| Columns | %s |" % ", ".join(s["cols"][:12]) + (" ..." if len(s["cols"]) > 12 else ""), ""]
    man = [f for f in files if f.endswith("manifest.jsonl")]
    if man:
        try:
            e = json.loads(read(os.path.join(path, man[0])).splitlines()[0]); st = e.get("settings", {})
            body += ["## Settings recorded by the harness", "", "| Item | Value |", "|---|---|",
                     "| Processes per cell | %s |" % st.get("processes"), "| Timed repetitions | %s |" % st.get("reps"), "| Warm-ups | %s |" % st.get("warmup"),
                     "| Launcher | %s |" % st.get("launcher"), "| Binary SHA-256 | `%s` |" % e.get("bin_sha256", "n/a"), "| Matrix SHA-256 | `%s` |" % e.get("matrix_sha256", "n/a"), ""]
        except Exception: pass
    red = [r for r in json.load(open(os.path.join(HERE, "assembly-log.json")))["redacted"] if camp_name and any(r["file"].endswith("/" + os.path.basename(f)) and os.path.basename(camp) in r["file"] for f in files)]
    if red:
        body += ["## Redaction", "", "One comment line that named a private machine was replaced. SHA-256 of the original, as the manifests recorded it:", ""]
        body += ["- `%s`: original `%s`, published `%s`" % (r["file"].split("/", 1)[1], r["sha256_original"], r["sha256_published"]) for r in red] + [""]
    body += ["## Files", ""] + ["- `%s`" % f for f in files[:60]] + (["- ... and %d more" % (len(files) - 60)] if len(files) > 60 else [])
    return "\n".join(body) + "\n"

def campaign_note(path):
    n = NODE[path]; d = os.path.basename(path); s = short_of(path); inst, cpu, ncpu, src = machine_of(path); st = status_of(path)
    leaves = [c for c in n["children"]]
    figs = sorted(k for k in paper_fig if s in figure_campaigns(k))
    body = ["---", "type: campaign", "id: %s" % d, "machine: %s" % inst, "status: %s" % st, "---", "", "# %s" % d, "",
            "Up: %s" % link(path, n["parent"]), "",
            "| Item | Value |", "|---|---|", "| Machine | %s (%s, %s logical CPUs; type %s) |" % (inst, cpu, ncpu, src or "not recorded"),
            "| Run marker | %s |" % st, "| Size | %.1f MB |" % size_mb(path), "| Measurement leaves | %d |" % len(leaves),
            "| Rows in `cells*.csv` | %s |" % (cells.get(s) or "none") , ""]
    ro = roles.get(s)
    if ro: body += ["Role (suggested from the name and the campaign table, to be confirmed by the author): **%s**. Used in: %s. %s" % (ro["role"], ro["used_in"], ro["note"]), ""]
    if figs:
        body += ["## Figures that read this campaign", ""] + [fig_embed(path, k) for k in figs] + [""]
        body += ["Figure notes: " + ", ".join("[%s](%s)" % (k, rel(os.path.join(path, "x.md"), os.path.join(FIG, k + ".md"))) for k in figs), ""]
    body += ["## Leaves", "", "| Leaf | Files | Rows (csv) | Algorithms | Types | n |", "|---|---|---|---|---|---|"]
    for c in leaves:
        nf = sum(len(fs) for _, _, fs in os.walk(c)); csvs = [os.path.join(r_, f) for r_, _, fs in os.walk(c) for f in fs if f.endswith(".csv")]
        rows = 0; algos = set(); types = set(); nmin = nmax = None
        for f in csvs[:8]:
            s_ = csv_summary(f)
            if s_:
                rows += s_["rows"]; algos |= set(s_.get("algo", [])); types |= set(s_.get("type", []))
                if "n" in s_: nmin = s_["n"][0] if nmin is None else min(nmin, s_["n"][0]); nmax = s_["n"][1] if nmax is None else max(nmax, s_["n"][1])
        body.append("| %s | %d | %s | %s | %s | %s |" % (link(path, c, os.path.basename(c)), nf, rows or "", ", ".join(sorted(algos)[:6]) + (" ..." if len(algos) > 6 else ""), ", ".join(sorted(types)), ("%d to %d" % (nmin, nmax)) if nmin else ""))
    return "\n".join(body) + "\n"

def study_note(path):
    n = NODE[path]; camps = n["children"]
    figs = sorted({k for k in paper_fig for c in camps if short_of(c) in figure_campaigns(k)})
    body = ["---", "type: study", "id: %s" % n["name"], "---", "", "# %s" % n["name"], "", "Up: %s" % link(path, n["parent"]), "",
            "| Campaign | Date | Machine | Status | Role (suggested) | Leaves | Size |", "|---|---|---|---|---|---|---|"]
    for c in camps:
        inst = machine_of(c)[0]; ro = roles.get(short_of(c))
        body.append("| %s | %s | %s | %s | %s | %d | %.1f MB |" % (link(path, c), os.path.basename(c)[:10], inst, status_of(c), ro["role"] if ro else ("read by figures" if any(short_of(c) in figure_campaigns(k) for k in paper_fig) else "unclassified"), len(NODE[c]["children"]), size_mb(c)))
    rel_rows = [(short_of(c), roles[short_of(c)]["note"]) for c in camps if short_of(c) in roles and re.search(r'supersed|rerun|reemplaz', roles[short_of(c)]["note"] + roles[short_of(c)]["role"], re.I)]
    if rel_rows: body += ["", "## Relations between campaigns", ""] + ["- `%s`: %s" % r for r in rel_rows]
    if figs: body += ["", "## Figures built from this study", ""] + [fig_embed(path, k) for k in figs[:4]] + ["", "All: " + ", ".join("[%s](%s)" % (k, rel(os.path.join(path, "x.md"), os.path.join(FIG, k + ".md"))) for k in figs)]
    return "\n".join(body) + "\n"

def platform_note(path):
    n = NODE[path]; studies = n["children"]; camps = [c for s in studies for c in NODE[s]["children"]]
    insts = sorted({machine_of(c)[0] for c in camps})
    body = ["---", "type: platform", "id: %s" % n["name"], "---", "", "# %s" % n["name"], "", "Up: %s" % link(path, n["parent"]), "",
            "Instances: %s." % ", ".join(insts), "", "| Study | Campaigns | Leaves | Size |", "|---|---|---|---|"]
    for s in studies:
        cs = NODE[s]["children"]; body.append("| %s | %d | %d | %.1f MB |" % (link(path, s), len(cs), sum(len(NODE[c]["children"]) for c in cs), size_mb(s)))
    return "\n".join(body) + "\n"

def root_note(path):
    plats = NODE[path]["children"]; ncamp = sum(len(NODE[s]["children"]) for p in plats for s in NODE[p]["children"])
    nleaf = sum(len(NODE[c]["children"]) for p in plats for s in NODE[p]["children"] for c in NODE[s]["children"])
    body = ["---", "type: root", "id: pvsm-data", "---", "", "# PVSM measurements", "",
            "Every measurement of the paper, as a tree: platform, study, campaign, leaf. A leaf is one measurement unit (a result table with its manifest and log). Leaves link only upward. Navigate with the notes in each folder (the same text is in `README.md` and in the note named after the folder).", "",
            "- %d campaigns, %d measurement leaves, %.1f MB." % (ncamp, nleaf, size_mb(path)),
            "- Figures of the paper and the supplement, with the data they read: [figures](%s)." % rel(os.path.join(path, "x.md"), os.path.join(FIG, "figures.md")), "",
            "| Platform | Studies | Campaigns | Leaves | Size |", "|---|---|---|---|---|"]
    for p in plats:
        ss = NODE[p]["children"]; cs = [c for s in ss for c in NODE[s]["children"]]
        body.append("| %s | %d | %d | %d | %.1f MB |" % (link(path, p), len(ss), len(cs), sum(len(NODE[c]["children"]) for c in cs), size_mb(p)))
    if "F1_endpoint_x86" in paper_fig: body += ["", fig_embed(path, "F1_endpoint_x86")]
    return "\n".join(body) + "\n"

def write_pair(path, text):
    name = NODE[path]["name"]
    open(os.path.join(path, name + ".md"), "w").write(text); open(os.path.join(path, "README.md"), "w").write(text)

for p, n in NODE.items():
    lv = n["level"]
    write_pair(p, {0: root_note, 1: platform_note, 2: study_note, 3: campaign_note, 4: leaf_note}[lv](p))

# ---------- figures folder
for k, uses in paper_fig.items():
    if not os.path.exists(os.path.join(FIG, k + ".pdf")): continue
    camps = sorted(figure_campaigns(k)); dirs_ = {short_of(c): c for c in NODE if NODE[c]["level"] == 3}
    body = ["---", "type: figure", "id: %s" % k, "---", "", "# %s" % k, "", "Up: [figures](figures.md)", "", "![%s](%s.png)" % (k, k), "", "PDF: [%s.pdf](%s.pdf)" % (k, k), "", "## Where it appears", ""]
    body += ["- %s, `%s`, label `%s`. %s" % u for u in uses]
    body += ["", "## Data it reads", ""] + (["- " + link(FIG + "/x", dirs_[c]) if False else "- [%s](%s)" % (os.path.basename(dirs_[c]), rel(os.path.join(FIG, "x.md"), os.path.join(dirs_[c], os.path.basename(dirs_[c]) + ".md"))) for c in camps if c in dirs_] or ["- The figure is drawn by a script inside a campaign directory, or from values quoted in the text."]) + [""]
    open(os.path.join(FIG, k + ".md"), "w").write("\n".join(body) + "\n")
idx = ["---", "type: figures-index", "id: figures", "---", "", "# Figures", "", "Up: [data](%s)" % rel(os.path.join(FIG, "x.md"), os.path.join(D, "pvsm-data.md")), "", "| Figure | Appears in |", "|---|---|"]
for k, uses in paper_fig.items():
    if os.path.exists(os.path.join(FIG, k + ".png")): idx.append("| [%s](%s.md) | %s |" % (k, k, ", ".join(sorted({u[0] + " " + u[1].replace('.tex', '') for u in uses}))))
for nm in ("figures.md", "README.md"): open(os.path.join(FIG, nm), "w").write("\n".join(idx) + "\n")
print(len(NODE), "nodes;", len([1 for n in NODE.values() if n["level"] == 4]), "leaves;", len(paper_fig), "figure entries")
