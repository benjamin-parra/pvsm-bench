---
type: leaf
id: c9g-boost-unbound--NB2_boost_unbound
campaign: 2026-11-12_aws-c9g-boost-unbound
---

# c9g-boost-unbound--NB2_boost_unbound

Up: [2026-11-12_aws-c9g-boost-unbound](../2026-11-12_aws-c9g-boost-unbound.md)

Measurement unit `NB2_boost_unbound` of campaign `2026-11-12_aws-c9g-boost-unbound`. This node links only upward.

## `NB2_boost_unbound.csv`

| Item | Value |
|---|---|
| Rows | 99 |
| algo | boost_bis |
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
| Matrix SHA-256 | `26153cb756f149ae5a240fc2600ca3b7bf45afc6d1b4f0f10c4039fa42a6df74` |

## Files

- `NB2_boost_unbound.csv`
- `NB2_boost_unbound.csv.manifest.jsonl`
- `NB2_boost_unbound.log`
