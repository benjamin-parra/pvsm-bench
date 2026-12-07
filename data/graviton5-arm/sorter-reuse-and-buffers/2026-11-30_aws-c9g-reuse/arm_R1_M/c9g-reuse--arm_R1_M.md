---
type: leaf
id: c9g-reuse--arm_R1_M
campaign: 2026-11-30_aws-c9g-reuse
---

# c9g-reuse--arm_R1_M

Up: [2026-11-30_aws-c9g-reuse](../2026-11-30_aws-c9g-reuse.md)

Measurement unit `arm_R1_M` of campaign `2026-11-30_aws-c9g-reuse`. This node links only upward.

## `arm_R1_M.csv`

| Item | Value |
|---|---|
| Rows | 600 |
| algo | pvsm, ips4o_reuse |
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
| Binary SHA-256 | `34be4a2c7dd2fd846c05616671ca768d0ca0fbaf137f4832acc6377875d69d3a` |
| Matrix SHA-256 | `e4444ab2aa292a9558e120d3f8802421f7b94de7444b50339bbb749d03f7ba4f` |

## Files

- `arm_R1_M.csv`
- `arm_R1_M.csv.manifest.jsonl`
- `arm_R1_M.log`
- `arm_R1_M.txt`
