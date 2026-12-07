---
type: campaign
id: 2026-11-01_aws-m8a16x-levelB
machine: m8a.16xlarge
status: DONE
---

# 2026-11-01_aws-m8a16x-levelB

Up: [zen5-x86-linux--preliminary-and-smoke](../zen5-x86-linux--preliminary-and-smoke.md)

| Item | Value |
|---|---|
| Machine | m8a.16xlarge (AMD EPYC 9R45, 64 logical CPUs; type inferred from CPU and threads) |
| Run marker | DONE |
| Size | 0.7 MB |
| Measurement leaves | 2 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **preliminary**. Used in: Section 5.8 (roofline inputs). STREAM bandwidth of the Zen 5 family instance

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [run-info](run-info/m8a16x-levelB--run-info.md) | 7 | 1027 | ips4o, pvsm, vqsort, xss, xss_omp | u32, u64 | 16777216 to 134217728 |
| [stream-run1](stream-run1/m8a16x-levelB--stream-run1.md) | 1 | 7 |  |  |  |
