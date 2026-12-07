---
type: leaf
id: m8azn-metal-isa--T11b_avx512
campaign: 2026-11-26_aws-m8azn-metal-isa
---

# m8azn-metal-isa--T11b_avx512

Up: [2026-11-26_aws-m8azn-metal-isa](../2026-11-26_aws-m8azn-metal-isa.md)

Measurement unit `T11b_avx512` of campaign `2026-11-26_aws-m8azn-metal-isa`. This node links only upward.

## `T11b_avx512.csv`

| Item | Value |
|---|---|
| Rows | 400 |
| algo | xss, pvsm, ips4o, xss_omp |
| type | u32, u64 |
| dist | uniform |
| n | 16777216 to 1073741824 |
| threads | 1, 48 |
| Columns | schema, run_id, utc_start, host, cpu, cores, logical_cpus, os, compiler, flags, src_sha256, git | ...

## Settings recorded by the harness

| Item | Value |
|---|---|
| Processes per cell | 5 |
| Timed repetitions | 5 |
| Warm-ups | 2 |
| Launcher | numactl --interleave=all |
| Binary SHA-256 | `fdf6f05ba96cd8c06b17408691ae81cd666f48f76e9bb661c66e8d0a559ef7ea` |
| Matrix SHA-256 | `112fcf6934bd1c136125a9c1e25f70b543f750cc0f539f1e7e60f3802c8f3740` |

## Files

- `T11b_avx512.csv`
- `T11b_avx512.csv.manifest.jsonl`
- `T11b_avx512.log`
