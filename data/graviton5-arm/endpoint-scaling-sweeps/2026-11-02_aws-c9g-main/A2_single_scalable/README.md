---
type: leaf
id: c9g-main--A2_single_scalable
campaign: 2026-11-02_aws-c9g-main
---

# c9g-main--A2_single_scalable

Up: [2026-11-02_aws-c9g-main](../2026-11-02_aws-c9g-main.md)

Measurement unit `A2_single_scalable` of campaign `2026-11-02_aws-c9g-main`. This node links only upward.

## `A2_single_scalable.csv`

| Item | Value |
|---|---|
| Rows | 72 |
| algo | pvsm, vqsort |
| type | f32, f64, u32, u64 |
| dist | uniform |
| n | 16777216 to 33554432 |
| threads | 1 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `34be4a2c7dd2fd846c05616671ca768d0ca0fbaf137f4832acc6377875d69d3a` |
| Matrix SHA-256 | `40a77b5a0342af813f2904b4516aeb58693c61194c81546d663bf848aac92626` |

## Files

- `A2_single_scalable.csv`
- `A2_single_scalable.csv.manifest.jsonl`
- `A2_single_scalable.log`
