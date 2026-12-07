---
type: leaf
id: c9g-main--A3_scaling_scalable
campaign: 2026-11-02_aws-c9g-main
---

# c9g-main--A3_scaling_scalable

Up: [2026-11-02_aws-c9g-main](../2026-11-02_aws-c9g-main.md)

Measurement unit `A3_scaling_scalable` of campaign `2026-11-02_aws-c9g-main`. This node links only upward.

## `A3_scaling_scalable.csv`

| Item | Value |
|---|---|
| Rows | 252 |
| algo | pvsm, ips4o |
| type | u32, u64 |
| dist | uniform |
| n | 134217728 to 134217728 |
| threads | 1, 2, 4, 8, 16, 32, 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `34be4a2c7dd2fd846c05616671ca768d0ca0fbaf137f4832acc6377875d69d3a` |
| Matrix SHA-256 | `97e58b208a1dd697d70f02adf497620af561283c4f9bed840150326471d4ac1f` |

## Files

- `A3_scaling_scalable.csv`
- `A3_scaling_scalable.csv.manifest.jsonl`
- `A3_scaling_scalable.log`
