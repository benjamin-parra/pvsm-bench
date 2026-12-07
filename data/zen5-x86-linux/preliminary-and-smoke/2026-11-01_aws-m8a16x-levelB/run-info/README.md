---
type: leaf
id: m8a16x-levelB--run-info
campaign: 2026-11-01_aws-m8a16x-levelB
---

# m8a16x-levelB--run-info

Up: [2026-11-01_aws-m8a16x-levelB](../2026-11-01_aws-m8a16x-levelB.md)

Measurement unit `run-info` of campaign `2026-11-01_aws-m8a16x-levelB`. This node links only upward.

## `stream.csv`

| Item | Value |
|---|---|
| Rows | 7 |
| threads | 1, 2, 4, 8, 16, 32, 64 |
| Columns | threads, copy, scale, add, triad, memcpy_rw_GBs |

## `sweep.csv`

| Item | Value |
|---|---|
| Rows | 1020 |
| algo | xss, pvsm, ips4o, vqsort, xss_omp |
| type | u32, u64 |
| dist | uniform |
| n | 16777216 to 134217728 |
| threads | 1, 8, 16, 32, 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 5 |
| Warm-ups | 1 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `98e6dc70872ba992a2295ae7536827aa5b62258634c61a202ad41b97724cdd67` |
| Matrix SHA-256 | `19bb0d4e009c0102731d52a112cc51af5af9f150cdfa40de240fbc28bce626e0` |

## Files

- `DONE`
- `compress_micro.txt`
- `machine.txt`
- `run.log`
- `stream.csv`
- `sweep.csv`
- `sweep.csv.manifest.jsonl`
