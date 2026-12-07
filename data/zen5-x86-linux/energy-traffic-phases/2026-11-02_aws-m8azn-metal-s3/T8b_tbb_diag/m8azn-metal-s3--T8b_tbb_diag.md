---
type: leaf
id: m8azn-metal-s3--T8b_tbb_diag
campaign: 2026-11-02_aws-m8azn-metal-s3
---

# m8azn-metal-s3--T8b_tbb_diag

Up: [2026-11-02_aws-m8azn-metal-s3](../2026-11-02_aws-m8azn-metal-s3.md)

Measurement unit `T8b_tbb_diag` of campaign `2026-11-02_aws-m8azn-metal-s3`. This node links only upward.

## `T8b_tbb_diag.csv`

| Item | Value |
|---|---|
| Rows | 144 |
| algo | tbb, std_par |
| type | u32 |
| dist | uniform, exponential, almost_sorted |
| n | 33554432 to 33554432 |
| threads | 4, 8, 16, 24, 32, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 3 |
| Timed repetitions | 3 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `e59318f058bf27659e1e3dd5dd02bea4d116cacea8fbe1aa1b4d40462efeaa8a` |
| Matrix SHA-256 | `9c8a813a2ae1bab1ec8411214861e348b4b0efcde0a647c0f1a7652b536c7f4e` |

## Files

- `T8b_tbb_diag.csv`
- `T8b_tbb_diag.csv.manifest.jsonl`
- `T8b_tbb_diag.log`
