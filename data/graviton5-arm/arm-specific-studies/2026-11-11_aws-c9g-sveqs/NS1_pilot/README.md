---
type: leaf
id: c9g-sveqs--NS1_pilot
campaign: 2026-11-11_aws-c9g-sveqs
---

# c9g-sveqs--NS1_pilot

Up: [2026-11-11_aws-c9g-sveqs](../2026-11-11_aws-c9g-sveqs.md)

Measurement unit `NS1_pilot` of campaign `2026-11-11_aws-c9g-sveqs`. This node links only upward.

## `NS1_pilot.csv`

| Item | Value |
|---|---|
| Rows | 42 |
| algo | pvsm, ips4o, sveqs, vqsort, sveqs_seq |
| type | f64, i32 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 33554432 |
| threads | 1, 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `8e622425ce685e763b030c1bd0fbd6356cceac01935aa86bfa693c0c06e3aa02` |
| Matrix SHA-256 | `5819726453f23d75c7e53e57888548f38ec4ae036adff49c6ac0fc70bb2a19da` |

## Files

- `NS1_pilot.csv`
- `NS1_pilot.csv.manifest.jsonl`
- `NS1_pilot.log`
