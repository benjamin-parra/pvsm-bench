---
type: leaf
id: m8azn-metal-main--T1_M
campaign: 2026-11-02_aws-m8azn-metal-main
---

# m8azn-metal-main--T1_M

Up: [2026-11-02_aws-m8azn-metal-main](../2026-11-02_aws-m8azn-metal-main.md)

Measurement unit `T1_M` of campaign `2026-11-02_aws-m8azn-metal-main`. This node links only upward.

## `T1_M.csv`

| Item | Value |
|---|---|
| Rows | 3200 |
| algo | pvsm, ips4o, pvsm_aa, xss_omp, pvsm_res |
| type | f32, f64, u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 33554432 |
| threads | 16, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 10 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `0a3300655fbd986119370f4c9b9613c24a7294c5ad88b07d2ec266a3314cd8fa` |
| Matrix SHA-256 | `6eb68065bf356b6a057322477eaf40884ef58bc566f0038600416e3b89946c58` |

## Files

- `T1_M.csv`
- `T1_M.csv.manifest.jsonl`
- `T1_M.log`
