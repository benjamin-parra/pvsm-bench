---
type: leaf
id: m8a-shuffle--S_shuf
campaign: 2026-11-30_aws-m8a-shuffle
---

# m8a-shuffle--S_shuf

Up: [2026-11-30_aws-m8a-shuffle](../2026-11-30_aws-m8a-shuffle.md)

Measurement unit `S_shuf` of campaign `2026-11-30_aws-m8a-shuffle`. This node links only upward.

## `S_shuf.csv`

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
| Binary SHA-256 | `d745d822bcc3e31540f7ae2be348ab736c5779d52a56a76028fce586d8bee018` |
| Matrix SHA-256 | `f3a7c5b596a55833164a4977f8535eb4c5cc88cda5653df622066f79a09dc534` |

## Files

- `S_shuf.csv`
- `S_shuf.csv.manifest.jsonl`
- `S_shuf.log`
