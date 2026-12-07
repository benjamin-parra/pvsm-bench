---
type: leaf
id: m8azn-metal-refs--T7a_refs_bound
campaign: 2026-11-02_aws-m8azn-metal-refs
---

# m8azn-metal-refs--T7a_refs_bound

Up: [2026-11-02_aws-m8azn-metal-refs](../2026-11-02_aws-m8azn-metal-refs.md)

Measurement unit `T7a_refs_bound` of campaign `2026-11-02_aws-m8azn-metal-refs`. This node links only upward.

## `T7a_refs_bound.csv`

| Item | Value |
|---|---|
| Rows | 650 |
| algo | pvsm, ips4o, gnu_parallel |
| type | u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 1073741824 |
| threads | 1, 4, 16, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `0e169a17cc55b688f9a246b5c5d772bf59a2ef45509cee2170cddc53d2a5118d` |
| Matrix SHA-256 | `71baff270e004b6a6bb921943dd6d640482232ef6e51cace09fa465cdbbb0e24` |

## Files

- `T7a_refs_bound.csv`
- `T7a_refs_bound.csv.manifest.jsonl`
- `T7a_refs_bound.log`
