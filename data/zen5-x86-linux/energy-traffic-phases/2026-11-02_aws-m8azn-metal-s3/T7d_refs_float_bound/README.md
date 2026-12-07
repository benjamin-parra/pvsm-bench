---
type: leaf
id: m8azn-metal-s3--T7d_refs_float_bound
campaign: 2026-11-02_aws-m8azn-metal-s3
---

# m8azn-metal-s3--T7d_refs_float_bound

Up: [2026-11-02_aws-m8azn-metal-s3](../2026-11-02_aws-m8azn-metal-s3.md)

Measurement unit `T7d_refs_float_bound` of campaign `2026-11-02_aws-m8azn-metal-s3`. This node links only upward.

## `T7d_refs_float_bound.csv`

| Item | Value |
|---|---|
| Rows | 72 |
| algo | gnu_parallel |
| type | f32, f64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 1073741824 |
| threads | 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `e59318f058bf27659e1e3dd5dd02bea4d116cacea8fbe1aa1b4d40462efeaa8a` |
| Matrix SHA-256 | `76ad1d3d52f82b190ad6a375635502a7aa859a604b386579058fad883845f96d` |

## Files

- `T7d_refs_float_bound.csv`
- `T7d_refs_float_bound.csv.manifest.jsonl`
- `T7d_refs_float_bound.log`
