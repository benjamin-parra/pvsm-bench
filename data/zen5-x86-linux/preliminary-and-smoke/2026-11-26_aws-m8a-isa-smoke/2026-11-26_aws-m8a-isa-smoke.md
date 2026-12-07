---
type: campaign
id: 2026-11-26_aws-m8a-isa-smoke
machine: m8a.xlarge
status: DONE
---

# 2026-11-26_aws-m8a-isa-smoke

Up: [zen5-x86-linux--preliminary-and-smoke](../zen5-x86-linux--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | m8a.xlarge (AMD EPYC 9R45, 4 logical CPUs; type declared) |
| Run marker | DONE |
| Size | 0.1 MB |
| Measurement leaves | 3 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **smoke**. Used in: none. Smoke test before the ISA control

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [T11b_avx2](T11b_avx2/m8a-isa-smoke--T11b_avx2.md) | 3 | 80 | ips4o, pvsm, xss, xss_omp | u32, u64 | 1048576 to 4194304 |
| [T11b_avx512](T11b_avx512/m8a-isa-smoke--T11b_avx512.md) | 3 | 80 | ips4o, pvsm, xss, xss_omp | u32, u64 | 1048576 to 4194304 |
| [run-info](run-info/m8a-isa-smoke--run-info.md) | 7 |  |  |  |  |
