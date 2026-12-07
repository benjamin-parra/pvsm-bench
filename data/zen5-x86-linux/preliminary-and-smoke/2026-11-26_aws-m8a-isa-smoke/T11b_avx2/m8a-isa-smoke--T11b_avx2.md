---
type: leaf
id: m8a-isa-smoke--T11b_avx2
campaign: 2026-11-26_aws-m8a-isa-smoke
---

# m8a-isa-smoke--T11b_avx2

Up: [2026-11-26_aws-m8a-isa-smoke](../2026-11-26_aws-m8a-isa-smoke.md)

Measurement unit `T11b_avx2` of campaign `2026-11-26_aws-m8a-isa-smoke`. This node links only upward.

## `T11b_avx2.csv`

| Item | Value |
|---|---|
| Rows | 80 |
| algo | xss, pvsm, ips4o, xss_omp |
| type | u32, u64 |
| dist | uniform |
| n | 1048576 to 4194304 |
| threads | 1, 4 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 1 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `5dc4e2e38f60c8b4b3aef966519bdb13014736587a04aabdc885c66450311cac` |
| Matrix SHA-256 | `40b8d61562ef7d403f3b366b2bfeed5e788d2a09a085a2aa64d7c8e4d43e5b60` |

## Files

- `T11b_avx2.csv`
- `T11b_avx2.csv.manifest.jsonl`
- `T11b_avx2.log`
