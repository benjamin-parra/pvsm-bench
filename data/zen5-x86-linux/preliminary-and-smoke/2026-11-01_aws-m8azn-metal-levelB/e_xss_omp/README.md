---
type: leaf
id: m8azn-metal-levelB--e_xss_omp
campaign: 2026-11-01_aws-m8azn-metal-levelB
---

# m8azn-metal-levelB--e_xss_omp

Up: [2026-11-01_aws-m8azn-metal-levelB](../2026-11-01_aws-m8azn-metal-levelB.md)

Measurement unit `e_xss_omp` of campaign `2026-11-01_aws-m8azn-metal-levelB`. This node links only upward.

## `e_xss_omp.csv`

| Item | Value |
|---|---|
| Rows | 5 |
| algo | xss_omp |
| type | u32 |
| dist | uniform |
| n | 134217728 to 134217728 |
| threads | 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 1 |
| Timed repetitions | 5 |
| Warm-ups | 1 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `98e6dc70872ba992a2295ae7536827aa5b62258634c61a202ad41b97724cdd67` |
| Matrix SHA-256 | `4e46f035d516b3e7dec5e3a713c69b1643308d24a4e1eedb84095eac76359393` |

## Files

- `e_xss_omp.csv`
- `e_xss_omp.csv.manifest.jsonl`
- `e_xss_omp.matrix`
