---
type: leaf
id: m8azn-metal-main--T3_nsweep
campaign: 2026-11-02_aws-m8azn-metal-main
---

# m8azn-metal-main--T3_nsweep

Up: [2026-11-02_aws-m8azn-metal-main](../2026-11-02_aws-m8azn-metal-main.md)

Measurement unit `T3_nsweep` of campaign `2026-11-02_aws-m8azn-metal-main`. This node links only upward.

## `T3_nsweep.csv`

| Item | Value |
|---|---|
| Rows | 300 |
| algo | pvsm, ips4o, xss_omp |
| type | u32, u64 |
| dist | uniform |
| n | 262144 to 4194304 |
| threads | 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `0a3300655fbd986119370f4c9b9613c24a7294c5ad88b07d2ec266a3314cd8fa` |
| Matrix SHA-256 | `e875a42641dbdec4d2c313181e3d0cfcd53d5dfc0231fbab902093832397d31c` |

## Files

- `T3_nsweep.csv`
- `T3_nsweep.csv.manifest.jsonl`
- `T3_nsweep.log`
