---
type: leaf
id: m8a-clang--S_clang
campaign: 2026-11-30_aws-m8a-clang
---

# m8a-clang--S_clang

Up: [2026-11-30_aws-m8a-clang](../2026-11-30_aws-m8a-clang.md)

Measurement unit `S_clang` of campaign `2026-11-30_aws-m8a-clang`. This node links only upward.

## `S_clang.csv`

| Item | Value |
|---|---|
| Rows | 200 |
| algo | pvsm, pvsm_phases |
| type | u32, u64 |
| dist | uniform |
| n | 16777216 to 268435456 |
| threads | 4 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `2c9f7713e8c63bbe50c887ac815a8ba1ec8f28753010a975f57fac84e2b2aebd` |
| Matrix SHA-256 | `f3a7c5b596a55833164a4977f8535eb4c5cc88cda5653df622066f79a09dc534` |

## Files

- `S_clang.csv`
- `S_clang.csv.manifest.jsonl`
- `S_clang.log`
