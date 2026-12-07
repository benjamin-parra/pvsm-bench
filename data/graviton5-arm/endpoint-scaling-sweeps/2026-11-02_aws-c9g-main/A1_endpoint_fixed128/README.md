---
type: leaf
id: c9g-main--A1_endpoint_fixed128
campaign: 2026-11-02_aws-c9g-main
---

# c9g-main--A1_endpoint_fixed128

Up: [2026-11-02_aws-c9g-main](../2026-11-02_aws-c9g-main.md)

Measurement unit `A1_endpoint_fixed128` of campaign `2026-11-02_aws-c9g-main`. This node links only upward.

## `A1_endpoint_fixed128.csv`

| Item | Value |
|---|---|
| Rows | 600 |
| algo | pvsm, ips4o |
| type | f32, f64, u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 33554432 |
| threads | 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `4d141268434b303eddd9015b6d8521b8a61419995fc824d7a1ec9f10c4a93875` |
| Matrix SHA-256 | `1273637a82f77e87b7eb873a568e83ecfc53d17bd9a93acf03ff2b5917f56aa4` |

## Files

- `A1_endpoint_fixed128.csv`
- `A1_endpoint_fixed128.csv.manifest.jsonl`
- `A1_endpoint_fixed128.log`
