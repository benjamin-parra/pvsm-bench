---
type: leaf
id: c9g-boost--NB1_pilot
campaign: 2026-11-12_aws-c9g-boost
---

# c9g-boost--NB1_pilot

Up: [2026-11-12_aws-c9g-boost](../2026-11-12_aws-c9g-boost.md)

Measurement unit `NB1_pilot` of campaign `2026-11-12_aws-c9g-boost`. This node links only upward.

## `NB1_pilot.csv`

| Item | Value |
|---|---|
| Rows | 342 |
| algo | pvsm, ips4o, sveqs, vqsort, std_sort, boost_bis, sveqs_seq |
| type | f64, i32 |
| dist | uniform |
| n | 16777216 to 33554432 |
| threads | 1, 2, 4, 8, 16, 32, 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `3f05060a06f639743b15b1f3c5c4b4735726e0d1548b39d4f632f52f959a80dc` |
| Matrix SHA-256 | `c60945357c86b1f63fabb50241a2496b3542469453a63709a5cd46b2340c1e2c` |

## Files

- `NB1_pilot.csv`
- `NB1_pilot.csv.manifest.jsonl`
- `NB1_pilot.log`
