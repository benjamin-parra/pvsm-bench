---
type: leaf
id: m8a-gen--G1_endpoint
campaign: 2026-11-02_aws-m8a-gen
---

# m8a-gen--G1_endpoint

Up: [2026-11-02_aws-m8a-gen](../2026-11-02_aws-m8a-gen.md)

Measurement unit `G1_endpoint` of campaign `2026-11-02_aws-m8a-gen`. This node links only upward.

## `G1_endpoint.csv`

| Item | Value |
|---|---|
| Rows | 630 |
| algo | pvsm, ips4o, pvsm_resort |
| type | f32, f64, u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 1073741824 |
| threads | 32 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 5 |
| Warm-ups | 1 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `9ac56d13ddcb04358f3fb51a80cfb1109c6510d0893aea7bfb6139abfcd67751` |
| Matrix SHA-256 | `8b7c31cf4780a5e67249d235afcb5065d644af923624824e3327a15fd136211d` |

## Files

- `G1_endpoint.csv`
- `G1_endpoint.csv.manifest.jsonl`
- `G1_endpoint.log`
