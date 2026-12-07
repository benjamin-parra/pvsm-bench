---
type: leaf
id: m8azn-metal-main--T11_isa_avx2
campaign: 2026-11-02_aws-m8azn-metal-main
---

# m8azn-metal-main--T11_isa_avx2

Up: [2026-11-02_aws-m8azn-metal-main](../2026-11-02_aws-m8azn-metal-main.md)

Measurement unit `T11_isa_avx2` of campaign `2026-11-02_aws-m8azn-metal-main`. This node links only upward.

## `T11_isa_avx2.csv`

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
| Binary SHA-256 | `b7488f70a201df63c3da9f44487b27e10a130b6682cadc9064d45f774e087f91` |
| Matrix SHA-256 | `0b66d4dfa4d41716bb6529c67f659614ee913f392c41f062e8eaed36ef0a19f2` |

## Files

- `T11_isa_avx2.csv`
- `T11_isa_avx2.csv.manifest.jsonl`
- `T11_isa_avx2.log`
