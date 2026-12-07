---
type: campaign
id: 2026-11-01_aws-m8azn-metal-levelB
machine: m8azn.metal-12xl
status: DONE
---

# 2026-11-01_aws-m8azn-metal-levelB

Up: [zen5-x86-linux--preliminary-and-smoke](../zen5-x86-linux--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | m8azn.metal-12xl (AMD EPYC 9R05 64-Core Processor, 48 logical CPUs; type inferred from CPU and threads) |
| Run marker | DONE |
| Size | 0.0 MB |
| Measurement leaves | 5 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **preliminary**. Used in: Section 5.8 (roofline inputs). STREAM and compress microbenchmarks on the metal instance

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [e_ips4o](e_ips4o/m8azn-metal-levelB--e_ips4o.md) | 3 | 5 | ips4o | u32 | 134217728 to 134217728 |
| [e_pvsm](e_pvsm/m8azn-metal-levelB--e_pvsm.md) | 3 | 10 | pvsm | u32 | 134217728 to 134217728 |
| [e_xss_omp](e_xss_omp/m8azn-metal-levelB--e_xss_omp.md) | 3 | 5 | xss_omp | u32 | 134217728 to 134217728 |
| [energy](energy/m8azn-metal-levelB--energy.md) | 1 | 4 | idle, ips4o, pvsm, xss_omp |  |  |
| [run-info](run-info/m8azn-metal-levelB--run-info.md) | 7 | 7 |  |  |  |
