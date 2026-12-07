---
type: leaf
id: c9g-ska--K2_pvsm
campaign: 2026-11-02_aws-c9g-ska
---

# c9g-ska--K2_pvsm

Up: [2026-11-02_aws-c9g-ska](../2026-11-02_aws-c9g-ska.md)

Measurement unit `K2_pvsm` of campaign `2026-11-02_aws-c9g-ska`. This node links only upward.

## `K2_pvsm.csv`

| Item | Value |
|---|---|
| Rows | 72 |
| algo | pvsm_ska, pvsm_phases |
| type | u32, u64 |
| dist | uniform, exponential |
| n | 16777216 to 134217728 |
| threads | 64 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `809248214cf4a481355e4a3828020f62649ecc622cd3b0b121ab47a8f67524d7` |
| Matrix SHA-256 | `c6a781738eb5cebd5ed163519791fd1b68e558d736073c9e08fcb34bf2cfdf27` |

## Files

- `K2_pvsm.csv`
- `K2_pvsm.csv.manifest.jsonl`
- `K2_pvsm.log`
