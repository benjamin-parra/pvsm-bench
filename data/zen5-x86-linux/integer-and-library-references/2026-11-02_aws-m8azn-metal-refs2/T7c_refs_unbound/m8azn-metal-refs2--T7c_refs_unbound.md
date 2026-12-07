---
type: leaf
id: m8azn-metal-refs2--T7c_refs_unbound
campaign: 2026-11-02_aws-m8azn-metal-refs2
---

# m8azn-metal-refs2--T7c_refs_unbound

Up: [2026-11-02_aws-m8azn-metal-refs2](../2026-11-02_aws-m8azn-metal-refs2.md)

Measurement unit `T7c_refs_unbound` of campaign `2026-11-02_aws-m8azn-metal-refs2`. This node links only upward.

## `T7c_refs_unbound.csv`

| Item | Value |
|---|---|
| Rows | 540 |
| algo | tbb, parlay, std_par, boost_bis |
| type | f32, f64, u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 1073741824 |
| threads | 4, 16, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `0e169a17cc55b688f9a246b5c5d772bf59a2ef45509cee2170cddc53d2a5118d` |
| Matrix SHA-256 | `3b977c7a682463f52694c5f120d9cc5228b9fb0f8ba1c00819820be81c29d278` |

## Files

- `T7c_refs_unbound.csv`
- `T7c_refs_unbound.csv.manifest.jsonl`
- `T7c_refs_unbound.log`
