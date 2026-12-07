#!/usr/bin/env python3
"""build_index.py: builds the hierarchical data index (markdown nodes with relative links).

    python3 analysis/build_index.py --results RESULTS_DIR --paper PAPER_DIR --out index/

Facts (machine, dates, files, rows, settings, which figure scripts read a campaign) are read from the
data, never typed by hand. Where no evidence links a directory to the paper, the node says so.
"""
import argparse, csv, json, os, re, collections

ap = argparse.ArgumentParser()
ap.add_argument("--results", required=True); ap.add_argument("--paper", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
R, P, O = a.results, a.paper, a.out
for sub in ("campaigns", "machines", "figures"): os.makedirs(os.path.join(O, sub), exist_ok=True)

def read(p):
    try: return open(p, errors="ignore").read()
    except OSError: return ""

dirs = sorted(d for d in os.listdir(R) if "_aws-" in d and os.path.isdir(os.path.join(R, d)))
short = lambda d: d.split("_aws-", 1)[1]

# ---- cells.csv: which campaigns are aggregated
cells = collections.Counter(); tiers = collections.defaultdict(set)
for r in csv.DictReader(open(os.path.join(R, "cells.csv"))):
    cells[r["campaign"]] += 1; tiers[r["campaign"]].add(r["tier"])
for extra in ("cells_normal.csv", "cells_sweep.csv"):
    p = os.path.join(R, extra)
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            cells[r["campaign"]] += 1; tiers[r["campaign"]].add(r["tier"])

# ---- make_figures.py sections -> campaigns read
mf = read(os.path.join(R, "make_figures.py"))
alias = {m.group(1): m.group(2) for m in re.finditer(r'^([A-Z][A-Za-z0-9_]*)\s*=\s*"([a-z0-9-]+)"', mf, re.M)}
for m in re.finditer(r'^([A-Z][A-Za-z0-9_, ]*)=\s*((?:"[a-z0-9-]+"\s*,?\s*)+)$', mf, re.M):
    names = [x.strip() for x in m.group(1).split(",") if x.strip()]; vals = re.findall(r'"([a-z0-9-]+)"', m.group(2))
    if len(names) == len(vals): alias.update(dict(zip(names, vals)))
secs = re.split(r'^# ---- ', mf, flags=re.M)[1:]
fig_camps = collections.OrderedDict()
for s in secs:
    title = s.split("\n", 1)[0]; fid = re.match(r'(F[0-9]+[a-z_A-Z0-9]*)', title)
    if not fid: continue
    fid = fid.group(1).rstrip(":")
    used = set(cells_c for cells_c in cells if re.search(r'["\']%s["\']' % re.escape(cells_c), s))
    for k, v in alias.items():
        if re.search(r'\b%s\b' % re.escape(k), s) and v in cells: used.add(v)
    for full in re.findall(r'(\d{4}-\d{2}-\d{2}_aws-[a-z0-9-]+)', s):
        used.add(full.split("_aws-", 1)[1])
    fig_camps.setdefault(fid, {"title": title.strip(), "camps": set()})["camps"] |= used
camp_figs = collections.defaultdict(set)
for fid, v in fig_camps.items():
    for c in v["camps"]: camp_figs[c].add(fid)

# ---- paper: where each final figure appears (body or supplement)
paper_use = collections.defaultdict(list)
for base, kind in ((os.path.join(P, "sections"), "paper"), (os.path.join(P, "supplement"), "supplement")):
    if not os.path.isdir(base): continue
    for fn in sorted(os.listdir(base)):
        if not fn.endswith(".tex"): continue
        t = read(os.path.join(base, fn))
        for m in re.finditer(r'\\includegraphics(?:\[[^\]]*\])?\{(?:final/)?([^}]+)\}.*?(?:\\caption\{(.*?)\}\s*\\label\{([^}]*)\})', t, re.S):
            paper_use[m.group(1)].append((kind, fn, m.group(3), re.sub(r'\s+', ' ', m.group(2))[:160]))

other = {}
for root_, _, fs_ in os.walk(os.path.join(R, "..")):
    if any(x in root_ for x in ("/.git", "/cloud/pkg", "/build", "/probes")): continue
    for f_ in fs_:
        if f_.endswith(".py") and f_ not in ("make_figures.py",):
            other[os.path.relpath(os.path.join(root_, f_), os.path.join(R, ".."))] = read(os.path.join(root_, f_))
def read_by(d):
    s_ = short(d); hits = []
    for f_, t_ in other.items():
        if d in t_ or re.search(r'["\']%s["\']' % re.escape(s_), t_): hits.append(f_)
    return sorted(hits)

def local_plot_scripts(d):
    return sorted(f for f in os.listdir(os.path.join(R, d)) if f.endswith(".py"))

def machine(d):
    t = read(os.path.join(R, d, "machine.txt"))
    inst = (re.search(r'instance-type=(\S+)', t) or [None, ""])[1]; src = "declared in machine.txt" if inst else ""
    cpu = (re.search(r'Model name:\s*(.+)', t) or [None, ""])[1].strip()
    n = (re.search(r'^CPU\(s\):\s*(\d+)', t, re.M) or [None, ""])[1]
    if not inst:
        fam = {("EPYC 9R05", "48"): "m8azn.metal-12xl", ("EPYC 9R45", "64"): "m8a.16xlarge", ("EPYC 9R45", "32"): "m8a.8xlarge",
               ("EPYC 9R45", "4"): "m8a.xlarge", ("EPYC 9R14", "64"): "m7a.16xlarge", ("EPYC 7R13", "64"): "m6a.16xlarge"}
        for (k, c), v in fam.items():
            if k in cpu and c == n: src = "inferred from CPU model and thread count"; inst = v; break
        if not inst and re.search(r'Neoverse|Graviton', t + cpu, re.I) or (not inst and "aarch64" in t):
            inst = {"64": "c9g.16xlarge", "4": "c9g.xlarge"}.get(n, ""); src = "inferred from architecture and thread count"
    if not inst:
        nm = os.path.basename(d)
        for pre, v in (("m8a16x", "m8a.16xlarge"), ("m8a8x", "m8a.8xlarge")):
            if "_aws-" + pre in nm: inst = v; src = "inferred from the directory name"
    return inst, cpu, n, src

def du(path):
    tot = 0
    for r, _, fs in os.walk(path):
        for f in fs: tot += os.path.getsize(os.path.join(r, f))
    return tot

roles = {}
rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'roles.csv')
if os.path.exists(rp):
    for r_ in csv.DictReader(open(rp)): roles[r_['campaign']] = r_
rows = []; by_machine = collections.defaultdict(list)
for d in dirs:
    p = os.path.join(R, d); s = short(d); files = os.listdir(p)
    inst, cpu, ncpu, msrc = machine(d)
    status = "FAIL" if "FAIL" in files else ("DONE" if "DONE" in files or "DONE_" in "".join(files) else "no marker")
    kind = "smoke or pilot" if re.search(r'smoke|mini', s) else ("failed" if status == "FAIL" else "campaign")
    csvs = sorted(f for f in files if f.endswith(".csv") and f not in ("idle.csv", "stream.csv", "sweep.csv"))
    man = [f for f in files if f.endswith(".manifest.jsonl")]
    sett = ""
    if man:
        try:
            e = json.loads(read(os.path.join(p, man[0])).splitlines()[0]); st = e.get("settings", {})
            sett = "processes=%s reps=%s warmup=%s launcher=%s" % (st.get("processes"), st.get("reps"), st.get("warmup"), st.get("launcher"))
        except Exception: pass
    inc = cells.get(s, 0)
    evid = []
    if inc: evid.append("aggregated in `cells*.csv` (%d rows)" % inc)
    if camp_figs.get(s): evid.append("read by `make_figures.py` for " + ", ".join(sorted(camp_figs[s])))
    rb = read_by(d)
    if rb: evid.append("read by script: " + ", ".join("`%s`" % x for x in rb[:4]))
    if local_plot_scripts(d): evid.append("own plot script: " + ", ".join(local_plot_scripts(d)))
    ro = roles.get(s)
    link = "evidence" if evid else ("author-roles" if ro else "no-evidence")
    rows.append(dict(msrc=msrc, dir=d, short=s, date=d[:10], inst=inst, cpu=cpu, ncpu=ncpu, status=status, kind=kind, ncsv=len(csvs),
                     sett=sett, role=ro, size=du(p), evid=evid, link=link, figs=sorted(camp_figs.get(s, [])), nfiles=len(files)))
    by_machine[inst or "unknown"].append(rows[-1])

def mb(x): return "%.1f MB" % (x / 1e6)

# ---- campaign nodes
for r in rows:
    body = ["---", "type: campaign", "id: %s" % r["dir"], "date: %s" % r["date"], "machine: %s" % (r["inst"] or "unknown"),
            "kind: %s" % r["kind"], "status: %s" % r["status"], "paper_link: %s" % r["link"], "---", "",
            "# %s" % r["dir"], "", "[Index](../README.md) > Campaigns > %s" % r["short"], "",
            "- **Machine:** [%s](../machines/%s.md) (%s, %s logical CPUs; instance type %s)" % (r["inst"] or "unknown", r["inst"] or "unknown", r["cpu"] or "n/a", r["ncpu"] or "n/a", r["msrc"] or "not recorded"),
            "- **Run marker:** %s. **Type by name:** %s." % (r["status"], r["kind"]),
            "- **Settings (first manifest):** %s" % (r["sett"] or "none recorded"),
            "- **Size:** %s in %d entries, %d result tables (`.csv`)." % (mb(r["size"]), r["nfiles"], r["ncsv"]),
            "- **Data:** [`data/%s/`](../../data/%s/)" % (r["dir"], r["dir"]), "",
            "## Link to the paper", ""]
    if r["evid"]:
        body += ["- " + e for e in r["evid"]]
        for f in r["figs"]:
            node = next((k for k in paper_use if k == f or k.startswith(f + "_")), None)
            body.append("- Figure: [%s](../figures/%s.md)" % (node, node) if node else "- `make_figures.py` section %s (no separate figure node)" % f)
    if r["role"]:
        body += ["- **Role (%s)**: %s. Used in: %s. %s" % ("suggested from the directory name and the campaign table, to be confirmed by the author", r["role"]["role"], r["role"]["used_in"], r["role"]["note"])]
    if not r["evid"] and not r["role"]:
        body.append("No script or aggregate table in this repository reads this directory, so this index cannot tie it to a figure or table. Author to classify (supporting measurement, superseded, or exploratory).")
    open(os.path.join(O, "campaigns", r["dir"] + ".md"), "w").write("\n".join(body) + "\n")

# ---- machine nodes
for m, rs in sorted(by_machine.items()):
    cpu = next((x["cpu"] for x in rs if x["cpu"]), "")
    body = ["---", "type: machine", "id: %s" % m, "---", "", "# %s" % m, "", "[Index](../README.md) > Machines", "",
            "- **CPU:** %s" % (cpu or "n/a"), "- **Campaigns:** %d" % len(rs), ""]
    body += ["- [%s](../campaigns/%s.md) (%s, %s)" % (x["short"], x["dir"], x["status"], x["kind"]) for x in rs]
    open(os.path.join(O, "machines", m + ".md"), "w").write("\n".join(body) + "\n")

# ---- figure nodes
fig_ids = sorted(set(fig_camps) | set(k for k in paper_use if re.match(r'F\d', k)))
def fig_key(f): return f
file_for = {}
for f in os.listdir(os.path.join(R, "figures_final")) if os.path.isdir(os.path.join(R, "figures_final")) else []:
    if f.endswith(".pdf"): file_for[f[:-4]] = f
for k in sorted(set(paper_use)):
    fid = k
    camps = set()
    sf = re.match(r'(F[0-9]+[a-z]?)', k)
    if sf:
        for fk, v in fig_camps.items():
            if fk == sf.group(1) or fk.startswith(sf.group(1)): camps |= v["camps"]
    body = ["---", "type: figure", "id: %s" % k, "---", "", "# %s" % k, "", "[Index](../README.md) > Figures", "", "## Where it appears", ""]
    for kind, fn, lab, cap in paper_use[k]:
        body.append("- %s, `%s`, label `%s`. Caption: %s" % (kind, fn, lab, cap))
    body += ["", "## Data it reads", ""]
    if camps:
        body += [("- [%s](../campaigns/%s.md)" % (c, d_)) if (d_ := next((x["dir"] for x in rows if x["short"] == c), None)) else "- %s (cells.csv campaign name, no directory of that name)" % c for c in sorted(camps)]
    else:
        body.append("No campaign found by reading `make_figures.py` (the figure may come from a script inside one campaign directory).")
    open(os.path.join(O, "figures", k + ".md"), "w").write("\n".join(body) + "\n")

# ---- root index and CSV
with open(os.path.join(O, "DATA-INDEX.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["directory", "date", "machine", "kind", "status", "paper_link", "figures_read", "size_mb", "role_suggested", "used_in_suggested"])
    for r in rows: w.writerow([r["dir"], r["date"], r["inst"], r["kind"], r["status"], r["link"], " ".join(r["figs"]), "%.1f" % (r["size"] / 1e6), (r["role"] or {}).get("role", ""), (r["role"] or {}).get("used_in", "")])
nev = sum(1 for r in rows if r["link"] == "no-evidence")
root = ["# Data index", "", "Hierarchical map of every measurement directory. Facts are generated from the data by `analysis/build_index.py`.", "",
        "- %d AWS campaign directories, %s in total. %d are tied to a figure or aggregate table by a script, %d have a role suggested from their name (to be confirmed by the author), %d have neither." % (len(rows), mb(sum(r["size"] for r in rows)), sum(1 for r in rows if r["link"] == "evidence"), sum(1 for r in rows if r["link"] == "author-roles"), nev),
        "- Machine-readable table: [`DATA-INDEX.csv`](DATA-INDEX.csv).", "", "## By machine", ""]
for m, rs in sorted(by_machine.items()): root.append("- [%s](machines/%s.md): %d campaigns" % (m, m, len(rs)))
root += ["", "## By figure", ""]
for k in sorted(paper_use): root.append("- [%s](figures/%s.md)" % (k, k))
root += ["", "## By campaign", "", "| Campaign | Machine | Kind | Status | Paper link |", "|---|---|---|---|---|"]
for r in rows: root.append("| [%s](campaigns/%s.md) | %s | %s | %s | %s |" % (r["dir"], r["dir"], r["inst"], r["kind"], r["status"], r["link"]))
open(os.path.join(O, "README.md"), "w").write("\n".join(root) + "\n")
print(len(rows), "campaigns;", nev, "without evidence;", len(paper_use), "figure nodes;", len(by_machine), "machines")
