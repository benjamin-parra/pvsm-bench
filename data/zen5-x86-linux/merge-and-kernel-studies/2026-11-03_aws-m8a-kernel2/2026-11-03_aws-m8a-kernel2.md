---
type: campaign
id: 2026-11-03_aws-m8a-kernel2
machine: m8a.xlarge
status: no marker
---

# 2026-11-03_aws-m8a-kernel2

Up: [zen5-x86-linux--merge-and-kernel-studies](../zen5-x86-linux--merge-and-kernel-studies.md)

| Item | Value |
|---|---|
| Machine | m8a.xlarge (AMD EPYC 9R45, 4 logical CPUs; type inferred from CPU and threads) |
| Run marker | no marker |
| Size | 0.6 MB |
| Measurement leaves | 2 |
| Rows in `cells*.csv` | none |

Role (suggested from the name and the campaign table, to be confirmed by the author): **supporting**. Used in: Supplement merge kernels. Merge-kernel study M3

## Leaves

| Leaf | Files | Rows (csv) | Algorithms | Types | n |
|---|---|---|---|---|---|
| [M3_kernel](M3_kernel/m8a-kernel2--M3_kernel.md) | 3 | 1050 | bin_hwy, bin_hwy_shuf, bin_intr, bin_intr_opt, vmm | u32, u64 | 65536 to 16777216 |
| [run-info](run-info/m8a-kernel2--run-info.md) | 2 |  |  |  |  |
