---
type: leaf
id: c9g-boost-smoke--NB0_smoke
campaign: 2026-11-12_aws-c9g-boost-smoke
---

# c9g-boost-smoke--NB0_smoke

Up: [2026-11-12_aws-c9g-boost-smoke](../2026-11-12_aws-c9g-boost-smoke.md)

Measurement unit `NB0_smoke` of campaign `2026-11-12_aws-c9g-boost-smoke`. This node links only upward.

## `NB0_smoke.csv`

| Item | Value |
|---|---|
| Rows | 22 |
| algo | pvsm, ips4o, sveqs, vqsort, std_sort, boost_bis, sveqs_seq |
| type | f64, i32 |
| dist | uniform |
| n | 1048576 to 1048576 |
| threads | 1, 2, 4 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 1 |
| Timed repetitions | 1 |
| Warm-ups | 1 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `3f05060a06f639743b15b1f3c5c4b4735726e0d1548b39d4f632f52f959a80dc` |
| Matrix SHA-256 | `128b5b5a111c97c65f81e57fddf074029081e0e995c3ec582decfa9302541d64` |

## Files

- `NB0_smoke.csv`
- `NB0_smoke.csv.manifest.jsonl`
- `NB0_smoke.log`
