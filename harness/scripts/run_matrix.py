#!/usr/bin/env python3
"""run_matrix.py — run a pre-registered matrix of cells, one process per cell.

    python3 harness/scripts/run_matrix.py --matrix harness/protocol/matrix.txt --out results/<dir>/raw.csv

Matrix file (see harness/protocol/matrix.txt):
    #@ key value          settings: reps, warmup, processes, seed, order_seed,
                          launcher (command prefix), env (KEY=VALUE, repeatable)
    # anything            comment
    algo type dist n threads
                          one cell per line; every field may be a comma list and
                          the line expands to the Cartesian product. n accepts
                          2^k and 1e6. threads: an integer, or phys (physical
                          cores), smt (logical CPUs), half (phys/2).

Design (DESIGN.md §4): `processes` rounds; in every round each cell runs once,
in an order shuffled with Random(order_seed + round) — a randomised complete
block design, so slow drift of the machine hits all algorithms alike. All
algorithms in a round sort the same input (seed + round). Sequential algorithms
always run with 1 thread. Every launch is logged to <out>.manifest.jsonl.

PVSM_* variables (PVSM_BUCKETS, PVSM_L3_BYTES, ...) change PVSM's Profile and thus
what is measured: inherited ones are removed from the children's environment (and
listed in the manifest); only `#@ env PVSM_...` lines of the matrix can set them.
"""
import argparse, hashlib, itertools, json, os, platform, random, re, shlex, subprocess, sys, time


def cpu_counts():
    logical = os.cpu_count() or 1
    try:  # Linux: one line per logical CPU with its (core, socket)
        out = subprocess.run(["lscpu", "-p=CORE,SOCKET"], capture_output=True, text=True, check=True).stdout
        phys = len({l for l in out.splitlines() if not l.startswith("#")})
    except (OSError, subprocess.CalledProcessError):
        phys = logical  # [assumption] no SMT information on this OS
    return phys, logical


def parse_n(tok):
    m = re.fullmatch(r"2\^(\d+)", tok)
    return 2 ** int(m.group(1)) if m else int(float(tok))


def parse_threads(tok, phys, logical):
    return {"phys": phys, "smt": logical, "half": max(1, phys // 2)}.get(tok) or int(tok)


def read_matrix(path, phys, logical):
    settings = {"reps": "10", "warmup": "1", "processes": "10", "seed": "0", "order_seed": "1",
                "launcher": "", "env": []}
    cells = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("#@"):
            key, _, value = line[2:].strip().partition(" ")
            if key == "env":
                settings["env"].append(value.strip())
            else:
                settings[key] = value.strip()
        elif line and not line.startswith("#"):
            fields = [f.split(",") for f in line.split()]
            if len(fields) != 5:
                sys.exit(f"bad cell (need: algo type dist n threads): {line}")
            for a, t, d, n, th in itertools.product(*fields):
                cells.append((a, t, d, parse_n(n), parse_threads(th, phys, logical)))
    return settings, cells


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--out", help="raw CSV (appended); required unless --expand")
    ap.add_argument("--bin", default=next((p for p in ("build/harness/pvsm_bench", "build/harness/pvsm_bench.exe",
                                                       "build/pvsm_bench", "build/pvsm_bench.exe")
                                           if os.path.exists(p)), None))
    ap.add_argument("--dry-run", action="store_true", help="print the launch order only")
    ap.add_argument("--rounds", help="run only rounds a:b (half-open) of the matrix, e.g. 0:5; for chunked campaigns")
    ap.add_argument("--timeout-s", type=float, default=0.0,
                    help="kill a launch after this many seconds (default: #@ timeout_s of the matrix, else 1800)")
    ap.add_argument("--expand", action="store_true",
                    help="print the matrix with one cell per line (for chunked runs) and exit")
    args = ap.parse_args()
    if not args.expand and not (args.bin and args.out):
        sys.exit("need --out, and --bin if build/harness/pvsm_bench is not found")

    phys, logical = cpu_counts()
    settings, cells = read_matrix(args.matrix, phys, logical)
    if args.expand:  # settings lines verbatim, then one resolved cell per line
        print("".join(l for l in open(args.matrix, encoding="utf-8") if l.startswith("#@")), end="")
        print("\n".join(f"{a} {t} {d} {n} {th}" for a, t, d, n, th in cells))
        return 0

    # Which algorithms exist for which type, and which are sequential.
    listing = subprocess.run([args.bin, "--list"], capture_output=True, text=True, check=True).stdout
    available = {(t, a): kind == "parallel" for t, a, _, kind in (l.split() for l in listing.splitlines())}
    cells = sorted({(a, t, d, n, th if available.get((t, a), True) else 1) for a, t, d, n, th in cells})

    # Whitelisted environment: only what a launch needs, plus the matrix's own `#@ env` lines. Anything else
    # inherited (MS_L1_ITEMS, GOMP_*, MALLOC_*, LD_PRELOAD, OMP_* ...) could change what is measured.
    keep = ("PATH", "HOME", "LANG", "LC_ALL", "USER", "TMPDIR", "LD_LIBRARY_PATH", "PVSM_BENCH_INSTANCE")
    env = {k: v for k, v in os.environ.items() if k in keep}
    dropped = sorted(k for k in os.environ if k not in keep)
    env.update(kv.split("=", 1) for kv in settings["env"])
    env["PVSM_BENCH_LAUNCHER"] = settings["launcher"]
    launcher = shlex.split(settings["launcher"])
    ver = subprocess.run([args.bin, "--version"], capture_output=True, text=True).stdout.strip()
    if settings.get("confirmatory") == "1" and ("git=nogit" in ver or "-dirty" in ver or "git=uncommitted" in ver):
        sys.exit(f"confirmatory matrix refuses a binary without a clean commit: {ver}")
    timeout_s = args.timeout_s or float(settings.get("timeout_s", 1800))
    r0, r1 = (0, int(settings["processes"]))
    if args.rounds:
        a, b = args.rounds.split(":"); r0, r1 = int(a), min(int(b), r1)
    manifest = open(args.out + ".manifest.jsonl", "a", encoding="utf-8")
    manifest.write(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                               "host": platform.node(), "matrix": args.matrix, "matrix_sha256": sha256(args.matrix),
                               "bin": args.bin, "bin_sha256": sha256(args.bin), "settings": settings,
                               "phys_cores": phys, "logical_cpus": logical, "cells": len(cells),
                               "dropped_env": dropped, "env_used": env, "version": ver, "rounds": [r0, r1], "timeout_s": timeout_s,
                               "algorithms": listing.splitlines()}) + "\n")

    failures = 0
    for rnd in range(r0, r1):
        # Randomised blocks: the cells that are compared with each other (same type, distribution, n,
        # threads, different algorithm) run next to each other in time; blocks and the order of the
        # algorithms inside a block are shuffled per round.
        rng = random.Random(int(settings["order_seed"]) + rnd)
        blocks = {}
        for c in cells:
            blocks.setdefault((c[1], c[2], c[3]), []).append(c)
        keys = sorted(blocks)
        rng.shuffle(keys)
        order = []
        for k in keys:
            blk = blocks[k]
            rng.shuffle(blk)
            order.extend(blk)
        for a, t, d, n, th in order:
            cmd = launcher + [args.bin, "--algo", a, "--type", t, "--dist", d, "--n", str(n),
                              "--threads", str(th), "--reps", settings["reps"], "--warmup", settings["warmup"],
                              "--seed", str(int(settings["seed"]) + rnd), "--csv", args.out]
            if args.dry_run:
                print(shlex.join(cmd))
                continue
            t0 = time.time()
            try:
                p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout_s)
                rc, err = p.returncode, p.stderr
            except subprocess.TimeoutExpired as e:
                rc, err = 124, (e.stderr or b"").decode(errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
            status = {0: "ok", 1: "WRONG_OUTPUT", 3: "unsupported", 124: "timeout"}.get(rc, f"exit_{rc}")
            failures += status not in ("ok", "unsupported")
            sys.stderr.write(f"[{rnd}] {status:12s} {err.strip().splitlines()[-1] if err.strip() else ''}\n")
            manifest.write(json.dumps({"event": "run", "round": rnd, "cmd": cmd, "status": status,
                                       "seconds": round(time.time() - t0, 3), "stderr": err[-2000:]}) + "\n")
            manifest.flush()
    manifest.write(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                               "failures": failures}) + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
