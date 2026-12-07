---
type: leaf
id: m8azn-metal-main--T10a_wait_active
campaign: 2026-11-02_aws-m8azn-metal-main
---

# m8azn-metal-main--T10a_wait_active

Up: [2026-11-02_aws-m8azn-metal-main](../2026-11-02_aws-m8azn-metal-main.md)

Measurement unit `T10a_wait_active` of campaign `2026-11-02_aws-m8azn-metal-main`. This node links only upward.

## `T10a_wait_active.csv`

| Item | Value |
|---|---|
| Rows | 150 |
| algo | pvsm, ips4o, xss_omp |
| type | u32, u64 |
| dist | uniform |
| n | 16777216 to 33554432 |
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
| Matrix SHA-256 | `e81c3d228d95d3ffc0ed7ffe5cbf5aeeea2c2e9e7fd02e43416995fdfea3400b` |

## Files

- `T10a_wait_active.csv`
- `T10a_wait_active.csv.manifest.jsonl`
- `T10a_wait_active.log`
