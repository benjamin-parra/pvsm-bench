---
type: leaf
id: m8azn-metal-main--T2_scaling
campaign: 2026-11-02_aws-m8azn-metal-main
---

# m8azn-metal-main--T2_scaling

Up: [2026-11-02_aws-m8azn-metal-main](../2026-11-02_aws-m8azn-metal-main.md)

Measurement unit `T2_scaling` of campaign `2026-11-02_aws-m8azn-metal-main`. This node links only upward.

## `T2_scaling.csv`

| Item | Value |
|---|---|
| Rows | 900 |
| algo | pvsm, ips4o, xss_omp |
| type | u32, u64 |
| dist | uniform |
| n | 134217728 to 134217728 |
| threads | 1, 2, 4, 8, 16, 32, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `0a3300655fbd986119370f4c9b9613c24a7294c5ad88b07d2ec266a3314cd8fa` |
| Matrix SHA-256 | `536249c0f2f33256f3db5264a4faa86c40ae230940403928cee2b0c98785deee` |

## Files

- `T2_scaling.csv`
- `T2_scaling.csv.manifest.jsonl`
- `T2_scaling.log`
