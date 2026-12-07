---
type: leaf
id: m8azn-merge--M2_kernels
campaign: 2026-11-02_aws-m8azn-merge
---

# m8azn-merge--M2_kernels

Up: [2026-11-02_aws-m8azn-merge](../2026-11-02_aws-m8azn-merge.md)

Measurement unit `M2_kernels` of campaign `2026-11-02_aws-m8azn-merge`. This node links only upward.

## `M2_kernels.csv`

| Item | Value |
|---|---|
| Rows | 2016 |
| algo | vmm, pairwise, tournament, concat_copy, gnu_multiway, re_sort_vqsort, re_sort_timsort |
| type | u32, u64 |
| dist | K2, K4, K8, K16, K32, K64, K128, K256 |
| n | 1048576 to 16777216 |
| threads | 1 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 1 |
| Launcher |  |
| Binary SHA-256 | `2c8d05018036a52d3fda42a7234cfff4efa52af7b639ec8fe7bb38c0c09d2300` |
| Matrix SHA-256 | `04e50db771f5b0955b8f01fb745d5bedbfd4f787b5af5c802d1c5758b22a248d` |

## Files

- `M2_kernels.csv`
- `M2_kernels.csv.manifest.jsonl`
- `M2_kernels.log`
