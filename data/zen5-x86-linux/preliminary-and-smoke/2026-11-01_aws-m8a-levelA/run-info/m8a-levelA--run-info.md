---
type: leaf
id: m8a-levelA--run-info
campaign: 2026-11-01_aws-m8a-levelA
---

# m8a-levelA--run-info

Up: [2026-11-01_aws-m8a-levelA](../2026-11-01_aws-m8a-levelA.md)

Measurement unit `run-info` of campaign `2026-11-01_aws-m8a-levelA`. This node links only upward.

## `smoke.csv`

| Item | Value |
|---|---|
| Rows | 429 |
| algo | tbb, xss, pvsm, ips4o, parlay, vqsort, std_par, xss_omp, std_sort, boost_bis, pvsm_inplace |
| type | f32, f64, i32, i64, u32, u64 |
| dist | zipf, sorted, reverse, uniform, all_equal, few_unique, exponential, almost_sorted |
| n | 1000000 to 1000000 |
| threads | 1, 8 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 1 |
| Timed repetitions | 3 |
| Warm-ups | 1 |
| Launcher |  |
| Binary SHA-256 | `98e6dc70872ba992a2295ae7536827aa5b62258634c61a202ad41b97724cdd67` |
| Matrix SHA-256 | `90d38ea02787722cc0ef4ca8d62651996e5e9ac5eb4c838d28ca430819de2048` |

## Files

- `compress_micro.txt`
- `machine.txt`
- `smoke.csv`
- `smoke.csv.manifest.jsonl`
- `smoke.log`
- `windows-smoke.txt`
