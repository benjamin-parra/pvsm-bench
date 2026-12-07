---
type: leaf
id: c9g-main--A1_endpoint_scalable
campaign: 2026-11-02_aws-c9g-main
---

# c9g-main--A1_endpoint_scalable

Up: [2026-11-02_aws-c9g-main](../2026-11-02_aws-c9g-main.md)

Measurement unit `A1_endpoint_scalable` of campaign `2026-11-02_aws-c9g-main`. This node links only upward.

## `A1_endpoint_scalable.csv`

| Item | Value |
|---|---|
| Rows | 900 |
| algo | pvsm, ips4o, pvsm_phases |
| type | f32, f64, u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 134217728 |
| threads | 2, 4, 8, 16, 32, 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `34be4a2c7dd2fd846c05616671ca768d0ca0fbaf137f4832acc6377875d69d3a` |
| Matrix SHA-256 | `bbfde0795fdc0bf948089e5eef681c982623d491bd167ac2b33da73ea17f8e89` |

## Files

- `A1_endpoint_scalable.csv`
- `A1_endpoint_scalable.csv.manifest.jsonl`
- `A1_endpoint_scalable.log`
