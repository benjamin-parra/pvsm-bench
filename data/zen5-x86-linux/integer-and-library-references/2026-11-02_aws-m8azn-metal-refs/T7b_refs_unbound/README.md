---
type: leaf
id: m8azn-metal-refs--T7b_refs_unbound
campaign: 2026-11-02_aws-m8azn-metal-refs
---

# m8azn-metal-refs--T7b_refs_unbound

Up: [2026-11-02_aws-m8azn-metal-refs](../2026-11-02_aws-m8azn-metal-refs.md)

Measurement unit `T7b_refs_unbound` of campaign `2026-11-02_aws-m8azn-metal-refs`. This node links only upward.

## `T7b_refs_unbound.csv`

| Item | Value |
|---|---|
| Rows | 215 |
| algo | tbb, parlay, std_par, boost_bis |
| type | f32, f64, u32, u64 |
| dist | uniform, exponential, almost_sorted |
| n | 16777216 to 134217728 |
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
| Matrix SHA-256 | `3141f1dd79098aef609975590625afc46c4100e2f1d4bf41e298b30be085b5e6` |

## Files

- `T7b_refs_unbound.csv`
- `T7b_refs_unbound.csv.manifest.jsonl`
- `T7b_refs_unbound.log`
