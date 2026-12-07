---
type: leaf
id: m8azn-metal-s3--T8_phases
campaign: 2026-11-02_aws-m8azn-metal-s3
---

# m8azn-metal-s3--T8_phases

Up: [2026-11-02_aws-m8azn-metal-s3](../2026-11-02_aws-m8azn-metal-s3.md)

Measurement unit `T8_phases` of campaign `2026-11-02_aws-m8azn-metal-s3`. This node links only upward.

## `T8_phases.csv`

| Item | Value |
|---|---|
| Rows | 475 |
| algo | pvsm_phases |
| type | u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 1073741824 |
| threads | 2, 4, 8, 16, 32, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `e59318f058bf27659e1e3dd5dd02bea4d116cacea8fbe1aa1b4d40462efeaa8a` |
| Matrix SHA-256 | `c6ca37c2287226ec29b5094f6f6de28705a227c426011596d4d00ec2213ee5b9` |

## Files

- `T8_phases.csv`
- `T8_phases.csv.manifest.jsonl`
- `T8_phases.log`
