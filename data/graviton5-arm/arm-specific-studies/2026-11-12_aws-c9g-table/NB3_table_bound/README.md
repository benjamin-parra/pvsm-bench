---
type: leaf
id: c9g-table--NB3_table_bound
campaign: 2026-11-12_aws-c9g-table
---

# c9g-table--NB3_table_bound

Up: [2026-11-12_aws-c9g-table](../2026-11-12_aws-c9g-table.md)

Measurement unit `NB3_table_bound` of campaign `2026-11-12_aws-c9g-table`. This node links only upward.

## `NB3_table_bound.csv`

| Item | Value |
|---|---|
| Rows | 96 |
| algo | pvsm, ips4o, sveqs |
| type | f64, i32 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 33554432 |
| threads | 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 2 |
| Timed repetitions | 3 |
| Warm-ups | 1 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `3f05060a06f639743b15b1f3c5c4b4735726e0d1548b39d4f632f52f959a80dc` |
| Matrix SHA-256 | `eb00555910dde5ae899826a01ad54d284c7db76f99b9dbcaf7f8d11e9dc19f1f` |

## Files

- `NB3_table_bound.csv`
- `NB3_table_bound.csv.manifest.jsonl`
- `NB3_table_bound.log`
